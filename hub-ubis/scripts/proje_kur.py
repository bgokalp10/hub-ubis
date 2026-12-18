#!/usr/bin/env python3
"""HUB işi için proje klasörünü kurar: veri/ betik/ teslim/ + OLGULAR.md + proje.json + ortak.js.

Örnek:
  python3 proje_kur.py --kisi "Ayşe Örnek" --unvan "Doç. Dr." \
      --program "İktisat Lisans Programı" --onek Iktisat --kok "~/Documents/HUB_Isleri"

Var olan klasöre ve dosyalara dokunmaz (yalnız eksik olanı ekler); yolu son satırda yazar.
--tarih-yenile verilirse var olan proje.json içinde yalnız tarih ve tarihUzun alanlarını günceller.
"""
import argparse, datetime, json, pathlib, re, shutil, sys

AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
CEVIR = str.maketrans("çğıöşüÇĞİÖŞÜâîûÂÎÛ", "cgiosuCGIOSUaiuAIU")


def duz(s):
    """Türkçe karakteri at, boşluğu alt çizgi yap: dosya ve klasör adı için."""
    return re.sub(r"[^A-Za-z0-9]+", "_", s.translate(CEVIR)).strip("_")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--kisi", required=True, help="Belgeyi imzalayacak kişinin adı soyadı")
    a.add_argument("--unvan", default="", help='Unvan, ör. "Doç. Dr." (bilinmiyorsa boş bırak, uydurma)')
    a.add_argument("--program", required=True, help='Programın ya da birimin tam adı, ör. "İktisat Lisans Programı"')
    a.add_argument("--onek", required=True, help="Dosya adı ön eki: programın ya da birimin kısa adı, Türkçe karaktersiz, ör. Iktisat")
    a.add_argument("--fakulte", default="İktisadi ve İdari Bilimler Fakültesi")
    a.add_argument("--universite", default="İstanbul Aydın Üniversitesi")
    a.add_argument("--kok", default=str(pathlib.Path.home() / "Documents/HUB_Isleri"),
                   help="Proje klasörünün açılacağı yer (varsayılan ~/Documents/HUB_Isleri)")
    a.add_argument("--tarih", default=None, help="YYYY-AA-GG (varsayılan bugün)")
    a.add_argument("--klasor", default=None, help="Var olan proje klasörünün tam yolu (ay değiştiyse --tarih-yenile ile birlikte ver)")
    a.add_argument("--tarih-yenile", action="store_true", help="Var olan proje.json'da tarih ve tarihUzun alanlarını güncelle")
    o = a.parse_args()

    if not re.fullmatch(r"[A-Za-z0-9_]+", o.onek):
        sys.exit("--onek yalnız harf, rakam ve alt çizgi içerir (Türkçe karakter yok)")
    t = datetime.date.fromisoformat(o.tarih) if o.tarih else datetime.date.today()
    kok = pathlib.Path(o.klasor).expanduser() if o.klasor else pathlib.Path(o.kok).expanduser() / f"{duz(o.kisi)}_HUB_{t:%Y-%m}"
    if o.klasor and not kok.is_dir():
        sys.exit(f"--klasor bulunamadı: {kok}")
    for alt in ("veri", "betik", "teslim"):
        (kok / alt).mkdir(parents=True, exist_ok=True)

    hazirlayan = f"{o.unvan} {o.kisi}".strip()
    proje = {
        "kurumSatiri": f"{o.universite} · {o.fakulte} · {o.program}",
        "hazirlayan": hazirlayan,
        "hitap": f"{o.fakulte} Dekanlığına",
        "onek": o.onek,
        "tarih": f"{t:%d-%m-%Y}",
        "tarihUzun": f"{t.day} {AYLAR[t.month - 1]} {t.year}",
    }
    yazilan = []

    pj = kok / "betik" / "proje.json"
    if not pj.exists():
        pj.write_text(json.dumps(proje, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        yazilan.append("betik/proje.json")
    elif o.tarih_yenile:
        eski = json.loads(pj.read_text(encoding="utf-8"))
        onceki = eski.get("tarih")
        eski["tarih"], eski["tarihUzun"] = proje["tarih"], proje["tarihUzun"]
        pj.write_text(json.dumps(eski, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"proje.json tarihi: {onceki} → {eski['tarih']} ({eski['tarihUzun']}). teslim/ içindeki eski tarihli dosyaları silmeyi unutma.")
    else:
        print("proje.json zaten var; dokunulmadı (tarih: " + json.loads(pj.read_text(encoding="utf-8")).get("tarih", "?") + "). Tarihi değiştirmek için --tarih-yenile.")

    ortak = kok / "betik" / "ortak.js"
    if not ortak.exists():
        shutil.copyfile(pathlib.Path(__file__).with_name("ortak.js"), ortak)
        yazilan.append("betik/ortak.js")

    olgu = kok / "veri" / "OLGULAR.md"
    if not olgu.exists():
        olgu.write_text(f"""# Olgular — {o.kisi} / {o.program} HUB işleri

Bu dosyada yazmayan sayı, kişi, kurum belgeye yazılmaz. Tarih: {proje['tarihUzun']}.

## Kişi ve program
- {hazirlayan}, {o.fakulte} {o.program}.
- Bu dönemki dersleri (UBİS): …

## Görev durumu (HUB, kimin oturumu, tarih-saat)
- Karşılama: … geciken · … açık görev · … gelecek ayda.
- Kısmı bekleyenler (işin adı, son tarih, beklenen çıktı, içermesi gereken): …
- Düzeltme istenen belgeler (kimin belgesi): …

## Görev–dosya eşlemesi
| İş (adıyla) | HUB görev no | Teslim dosyası | Durum (hazır / kısmen / yazılmadı) | Yüklendi mi (tarih) |
|---|---|---|---|---|
| … | … | … | … | hayır |

## Kaynaklar
- (her veri dosyası için: hangi ekran, hangi süzgeç, ne zaman, kaç satır; dosya adı)

## Sayılar
- (belgeye girecek her sayı; hangi dosyadan, hangi betikle)

## Bilinmeyenler (yazılmadı)
- …
""", encoding="utf-8")
        yazilan.append("veri/OLGULAR.md")

    print("Yeni yazılan:", ", ".join(yazilan) if yazilan else "yok (klasör zaten kuruluydu)")
    print(kok)


if __name__ == "__main__":
    main()
