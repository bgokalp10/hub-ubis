#!/usr/bin/env python3
"""Teslim klasöründeki (ya da verilen) Word belgelerini denetler.

Her .docx için:
  1) şema doğrulaması (docx skill'inin validate.py'si; bulunamazsa ya da Python 3.10'dan eskiyse atlanır)
  2) LibreOffice ile PDF (aynı klasöre, aynı adla)
  3) Word'deki her sözcük PDF'te de var mı (kaybolan tablo ve taşan metin böyle yakalanır)
  4) sayfa sayısı
  5) --goruntu verilirse sayfa görüntüleri (PNG): bunlara gözle bak

Örnek:
  python3 denetle.py "<proje>/teslim" --goruntu "<geçici klasör>/denet"
  python3 denetle.py belge1.docx belge2.docx --pdf-yok

validate.py başka yerdeyse: DOCX_VALIDATE=/yol/validate.py python3 denetle.py ...

Bir belge denetimi geçmezse çıkış kodu 1'dir.
"""
import argparse, collections, os, pathlib, re, shutil, subprocess, sys


def _validate_bul():
    """docx skill'inin şema doğrulayıcısını bilinen yerlerde ara."""
    adaylar = [os.environ.get("DOCX_VALIDATE"),
               pathlib.Path(__file__).resolve().parents[2] / "docx/scripts/office/validate.py",   # yan yana kurulu skill
               pathlib.Path.home() / ".claude/skills/docx/scripts/office/validate.py",
               "/mnt/skills/public/docx/scripts/office/validate.py"]
    for a in adaylar:
        if a and pathlib.Path(a).is_file():
            return pathlib.Path(a)
    return None


VALIDATE = _validate_bul()
SOFFICE = (shutil.which("soffice") or shutil.which("libreoffice")
           or "/Applications/LibreOffice.app/Contents/MacOS/soffice")


def calistir(*k, **kw):
    return subprocess.run([str(x) for x in k], capture_output=True, text=True, **kw)


def sozcukler(metin):
    # Satır sonu tirelemesini birleştir; harf ve rakam dizilerini say.
    metin = re.sub(r"(\w)-\n(\w)", r"\1\2", metin)
    return collections.Counter(re.findall(r"[^\W_]+", metin.casefold()))


def denetle(docx, pdf_uret, goruntu):
    s = {"ad": docx.name, "sema": "?", "eksik": "?", "sayfa": "?", "sorun": [], "not": []}

    if VALIDATE is None:
        s["sema"] = "atlandı"
        s["not"].append("şema doğrulaması atlandı: docx skill'inin validate.py dosyası bulunamadı")
    elif sys.version_info < (3, 10):
        s["sema"] = "atlandı"
        s["not"].append("şema doğrulaması atlandı: Python 3.10+ gerekir (bu: %d.%d)" % sys.version_info[:2])
    else:
        r = calistir(sys.executable, VALIDATE, docx)
        s["sema"] = "geçti" if "PASSED" in (r.stdout + r.stderr) else "KALDI"
        if s["sema"] != "geçti":
            s["sorun"].append("şema: " + (r.stdout + r.stderr).strip()[-300:])

    pdf = docx.with_suffix(".pdf")
    if pdf_uret:
        r = calistir(SOFFICE, "--headless", "--convert-to", "pdf", "--outdir", docx.parent, docx)
        if r.returncode != 0 or not pdf.exists():
            s["sorun"].append("PDF üretilemedi: " + (r.stderr or r.stdout).strip()[-200:])
            return s
    if not pdf.exists():
        s["sorun"].append("PDF yok (sözcük sayımı yapılamadı)")
        return s

    r = calistir("pandoc", docx, "-t", "plain", "--wrap=none")
    w = sozcukler(r.stdout)
    if r.returncode != 0 or not w:
        s["sorun"].append("Word metni okunamadı (pandoc): " + (r.stderr or "boş çıktı").strip()[-200:])
        return s
    p = sozcukler(calistir("pdftotext", pdf, "-").stdout)
    if not p:
        s["sorun"].append("PDF metni boş (pdftotext); belge görüntü olarak mı çıktı?")
    eksik = w - p
    s["eksik"] = sum(eksik.values())
    s["sozcuk"] = sum(w.values())
    if eksik:
        s["sorun"].append("PDF'te eksik sözcükler: " + ", ".join(f"{k}×{v}" for k, v in eksik.most_common(15)))

    m = re.search(r"Pages:\s+(\d+)", calistir("pdfinfo", pdf).stdout)
    s["sayfa"] = m.group(1) if m else "?"

    if goruntu:
        hedef = goruntu / docx.stem
        hedef.mkdir(parents=True, exist_ok=True)
        calistir("pdftoppm", "-png", "-r", "60", pdf, hedef / "s")
    return s


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("yollar", nargs="+", help="teslim klasörü ya da .docx dosyaları")
    a.add_argument("--goruntu", help="sayfa görüntülerinin yazılacağı klasör (geçici klasör ver)")
    a.add_argument("--pdf-yok", action="store_true", help="PDF üretme; var olan PDF'le karşılaştır")
    o = a.parse_args()

    yok = [x for x in ("pandoc", "pdftotext", "pdfinfo", "pdftoppm") if not shutil.which(x)]
    if not o.pdf_yok and not (shutil.which(SOFFICE) or pathlib.Path(SOFFICE).exists()):
        yok.append("soffice (LibreOffice)")
    if yok:
        sys.exit("Eksik araç: " + ", ".join(yok) + ". Bu araçlar olmadan betik çalışmaz; denetimi elle yap (references/belge.md 4. bölüm).")

    dosyalar = []
    for y in map(pathlib.Path, o.yollar):
        dosyalar += sorted(y.rglob("*.docx")) if y.is_dir() else [y]
    dosyalar = [d for d in dosyalar if not d.name.startswith("~$")]
    if not dosyalar:
        sys.exit("Denetlenecek .docx bulunamadı.")
    goruntu = pathlib.Path(o.goruntu) if o.goruntu else None

    kotu = 0
    for d in dosyalar:
        s = denetle(d, not o.pdf_yok, goruntu)
        durum = "SORUN" if s["sorun"] else "tamam"
        kotu += bool(s["sorun"])
        print(f"[{durum}] {s['ad']}\n        şema: {s['sema']} · sayfa: {s['sayfa']} · sözcük: {s.get('sozcuk', '?')} · PDF'te eksik: {s['eksik']}")
        for x in s["sorun"]:
            print("        ! " + x)
        for x in s.get("not", []):
            print("        · " + x)
    if goruntu:
        print(f"\nSayfa görüntüleri: {goruntu} (tablo taşması ve sayfa sonunda yalnız kalan başlık için gözle bak)")
    print(f"\n{len(dosyalar)} belge, {kotu} sorunlu.")
    sys.exit(1 if kotu else 0)


if __name__ == "__main__":
    main()
