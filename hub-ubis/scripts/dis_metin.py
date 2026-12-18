#!/usr/bin/env python3
"""Başka bir araca ya da modele yeniden yazdırılacak metin için üç iş (adlar dışarı çıkmasın, sayılar değişmesin).

  gizle  HARITA.json METIN        Kişi ve kurum adlarını yer tutucuya çevirir, sonucu yazdırır.
                                  Haritada kalan bir ad metinde duruyorsa hata verir (sızıntı).
  ac     HARITA.json METIN        Yer tutucuları adlara geri çevirir.
  denetle KAYNAK CEVAP            Cevapta kaynağın bütün sayıları, tırnak içi ifadeleri ve yer tutucuları
                                  duruyor mu; fazladan sayı eklenmiş mi; ortalama cümle uzunluğu.

HARITA.json örneği (gerçek ad → yer tutucu; yer tutucular [BÜYÜK_HARF] biçiminde):
  {"Ayşe Örnek Yılmaz": "[HOCA_1]", "Ayşe Hocam": "[HİTAP]", "Örnek Eyalet Üniversitesi": "[KURUM_1]",
   "İstanbul Aydın Üniversitesi": "[ÜNİVERSİTE]"}

Örnek:
  python3 dis_metin.py gizle harita.json taslak.md > gizli.md
  python3 dis_metin.py denetle gizli.md cevap.md
  python3 dis_metin.py ac harita.json cevap.md > son.md
"""
import collections, json, pathlib, re, sys

oku = lambda p: pathlib.Path(p).read_text(encoding="utf-8")
buyuk = lambda s: s.replace("i", "İ").replace("ı", "I").upper()  # Türkçe büyük harf
BAS = "A-ZÇĞİÖŞÜ"


def gizle(harita, metin):
    for ad in sorted(harita, key=len, reverse=True):  # uzun ad önce: tam ad, sonra parçaları
        metin = metin.replace(ad, harita[ad])
    kalan = [ad for ad in harita if re.search(re.escape(ad), metin, re.I)]
    # Soyad ve tek sözcük sızıntısı: haritadaki adların büyük harfle başlayan 3+ harfli parçaları (ör. "Can"),
    # hem yazıldığı gibi hem TAMAMI BÜYÜK biçimiyle aranır.
    parcalar = {p for ad in harita for p in re.findall(rf"[{BAS}][\wçğıöşü]{{2,}}", ad)}
    genel = {"University", "Üniversitesi", "Universitesi", "Hocam", "Hoca", "Fakültesi", "Programı", "Lisans", "Bölümü",
             "International", "The", "State", "College", "Institute", "Devlet", "Teknik"}
    temiz = re.sub(rf"\[[{BAS}0-9_]+\]", " ", metin)  # yer tutucuların kendisi sızıntı sayılmasın
    supheli = sorted(p for p in parcalar - genel
                     if re.search(r"\b" + re.escape(p) + r"\b", temiz) or re.search(r"\b" + re.escape(buyuk(p)) + r"\b", temiz))
    if kalan or supheli:
        sys.exit("SIZINTI: metinde hâlâ duruyor → " + ", ".join(kalan + supheli)
                 + "\nHaritaya bu yazılışı da ekle ya da metni düzelt; dışarıya böyle gönderme.")
    # Haritada olmayan adı betik göremez: cümle içinde art arda gelen büyük harfli sözcükleri göz atmak için listele.
    aday = collections.Counter(m.group(0) for m in re.finditer(
        rf"(?<![.!?:]\s)(?<!^)\b[{BAS}][\wçğıöşü.]+(?:\s+[{BAS}][\wçğıöşü.]+)+", temiz, re.M))
    if aday:
        print("GÖZ AT (haritada olmayan özel ad olabilir): " + "; ".join(k for k, _ in aday.most_common(25)), file=sys.stderr)
    print("Not: betik yalnız haritadaki adları tanır; göndermeden önce metni baştan sona oku.", file=sys.stderr)
    return metin


def ac(harita, metin):
    ters = {v: k for k, v in harita.items()}
    for yt in sorted(ters, key=len, reverse=True):
        metin = metin.replace(yt, ters[yt])
    kalan = sorted(set(re.findall(r"\[[A-ZÇĞİÖŞÜ0-9_]+\]", metin)))
    if kalan:
        print("UYARI: açılmayan yer tutucu: " + ", ".join(kalan), file=sys.stderr)
    return metin


def denetle(kaynak, cevap):
    duz = lambda s: s.replace("“", '"').replace("”", '"').replace("’", "'")
    k, c = duz(kaynak), duz(cevap)
    olcut = {
        "sayı": lambda s: collections.Counter(re.findall(r"\d+(?:[.,]\d+)?", s)),
        "tırnak içi ifade": lambda s: collections.Counter(re.findall(r'"([^"\n]+)"', s)),
        "yer tutucu": lambda s: collections.Counter(re.findall(r"\[[A-ZÇĞİÖŞÜ0-9_]+\]", s)),
    }
    sorun = 0
    for ad, f in olcut.items():
        a, b = f(k), f(c)
        eksik, fazla = a - b, b - a
        # Aynı sayının cümle birleştirme yüzünden bir kez az geçmesi olağan; hiç geçmemesi sorun.
        hic_yok = {x: n for x, n in eksik.items() if b[x] == 0}
        az = {x: n for x, n in eksik.items() if b[x] > 0}
        print(f"{ad}: kaynakta {sum(a.values())}, cevapta {sum(b.values())}")
        if hic_yok:
            sorun += 1; print("   ! cevapta HİÇ YOK:", dict(hic_yok))
        if fazla:
            sorun += 1; print("   ! cevapta fazladan:", dict(fazla))
        if az:
            print("   · daha az geçiyor (birleştirme olabilir, bak):", dict(az))
    cum = [x for x in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", c)) if len(x.split()) > 2]
    if cum:
        print(f"sözcük: kaynak {len(k.split())}, cevap {len(c.split())} · ortalama cümle {sum(len(x.split()) for x in cum) / len(cum):.1f} sözcük")
    if len(c.split()) < 0.5 * len(k.split()):
        sorun += 1; print("   ! cevap kaynağın yarısından kısa: araç metnin tamamını vermemiş olabilir")
    print("SONUÇ:", "sorun var, cevabı böyle kullanma" if sorun else "korunum tamam")
    return 1 if sorun else 0


def main():
    a = sys.argv[1:]
    if len(a) == 3 and a[0] in ("gizle", "ac"):
        harita = json.loads(oku(a[1]))
        sys.stdout.write((gizle if a[0] == "gizle" else ac)(harita, oku(a[2])))
    elif len(a) == 3 and a[0] == "denetle":
        sys.exit(denetle(oku(a[1]), oku(a[2])))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
