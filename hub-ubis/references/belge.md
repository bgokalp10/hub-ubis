# Belge üretimi: biçim, betik, dış model yazımı, denetim

## 1. Biçim

- Word (`.docx`) + aynı adla PDF. HTML yok. Uzun liste varsa ek olarak xlsx.
- A4, Arial 11 punto, tek renk (siyah metin, gri tablo başlığı). Renkli kutu, simge, kapak sayfası yok; dekanlığa giden resmî bir yazıdır.
- Baş: kurum satırı → başlık → dönem / tarih / hazırlayan → "… Dekanlığına". Son: "Bilgilerinize arz ederim." + ad. Bunları `basHeader()` ve `imza()` kurar.
- Bölüm sırası: **kapsam ve sınır** (verinin nereden, hangi tarihte alındığı; neyi kapsamadığı) → **bulgular** (tablo + iki üç cümle) → **ne anlama geliyor** → **öneriler** → varsa **eksikler / imza sahibinin bakması gerekenler**.
- Dil: düz Türkçe, kısa cümle. Jargon, İngilizce terim ve iç kısaltma yok ("GNO" gibi yerleşik olanlar ilk geçtiği yerde açılır). Yuvarlak ifade yerine sayı: "birçok öğrenci" değil "635 kayıtlı öğrencinin 41'i".
- Süreç anlatılmaz ("UBİS'e girildi, tablo indirildi" yok); yalnız verinin kaynağı ve sınırı söylenir.
- Kişisel veri: öğrenci adı ve numarası yok. Öğretim elemanı adları unvanıyla; unvanı UBİS/HUB ekranından ya da kullanıcıdan al, tahmin etme.
- Dosya adı: `dosyaAdi("Ara_Sinav_Basari_Analizi")` → `<Onek>_Ara_Sinav_Basari_Analizi_<GG-AA-YYYY>.docx`.

## 2. Betik kalıbı

Her belge için `betik/` altında numaralı bir betik. Sayı üreten iş Python'da (`01_veri_hazirla.py` → `veri/rapor_veri.json`), belge docx-js'te.

```js
// betik/03_danisma_saatleri_uret.js
const { iddia, veri, P, H, M, tablo, dosyaAdi, basHeader, imza, kaydet } = require("./ortak");

const SAAT = veri("danisma_saatleri.json");            // [{ad, saat, sure}]
iddia(SAAT.every((s) => s.sure >= 2), "haftalık en az iki saat");   // metindeki iddia veriyle sınanır

const c = [];
basHeader(c, "Öğrenci Geri Bildirim ve Danışma Saatleri Çizelgesi", ["2026–2027 Güz Dönemi"]);
c.push(P(`Bu çizelgede programa bağlı ${SAAT.length} öğretim elemanının ilan ettiği haftalık danışma saatleri gösterilmektedir.`, { keepNext: true }));
c.push(...tablo(["Öğretim elemanı", "Gün ve saat", "Haftalık süre"],
  SAAT.map((s) => [s.ad, s.saat, s.sure + " saat"]), [2900, 4898, 1500], { punto: 21 }));
imza(c);
kaydet(dosyaAdi("Ogrenci_Geri_Bildirim_ve_Danisma_Saatleri_Cizelgesi"), "Öğrenci Geri Bildirim ve Danışma Saatleri Çizelgesi", c);
```

Çalıştırma:

```bash
cd "<proje>" && export NODE_PATH="$(npm root -g)" && node betik/03_danisma_saatleri_uret.js
```

Kurallar ve nedenleri:
- **Sayı elle yazılmaz.** Metindeki sayı ya veri dosyasından şablon dizgesiyle gelir ya da `iddia()` ile veriye bağlanır. Veri yenilenince belge ya doğru sayıyla çıkar ya da hiç çıkmaz; yanlış sayıyla çıkmaz.
- **Tablo sütun genişlikleri toplamı 9298** (A4, kenar 2,3 cm); `tablo()` bunu sınar.
- **Tablodan önceki paragrafa `keepNext: true`.** Başlık satırı sayfa sonunda yalnız kalırsa LibreOffice PDF'inde tablo gövdesi düşebiliyor; `ortak.js` başlık hücresine `keepNext`, satırlara `cantSplit` koyar. Kısa tabloyu tek parça tutmak için `{ butun: true }`.
- `betik/proje.json` içindeki `tarih` (dosya adı) ve `tarihUzun` (belgedeki tarih) birlikte değişir. Başka bir gün yeniden üretirken `proje_kur.py`'yi aynı `--kisi`, `--program`, `--onek` ile ve `--tarih-yenile` ekleyerek çalıştır (iki alanı bugüne çeker, başka şeye dokunmaz); sonra eski tarihli dosyaları `teslim/`'den sil.
- Numaralı liste `N(metin, grup)`: aynı `grup` numarası saymayı sürdürür, yeni liste için yeni numara ver (`N("…", 1)`, `N("…", 2)`).
- Karmaşık belge (çok bölümlü form taslağı gibi) kendi yardımcılarını betiğin içinde tanımlar; `ortak.js`'i şişirme.
- docx-js kuralları için `docx` skill'i (madde işareti numbering ile, `\n` yok, tablo genişliği DXA).
- `node` ya da `docx` paketi ortamda yoksa `ortak.js` kullanılamaz: belgeyi ortamın Word üretme yoluyla, 1. bölümdeki biçime uyarak üret; sayıları yine veri dosyasından al ve belgeyi üretmeden önce her sayıyı veriyle karşılaştır.

## 3. Düz yazı ve adların korunması

Düz yazı bölümlerini yazdıktan sonra bir kez baştan sona sadeleştir: uzun cümleyi böl, sayıyı cümlenin başına yakın koy, aynı şeyi iki kez söyleyen cümleyi at. Tablolar, sayılar ve başlıklar bu turda değişmez.

Kullanıcı metnin başka bir araca, çeviri ya da yazım servisine ya da başka bir yapay zekâ modeline de yazdırılmasını isterse (bazı kullanıcıların kendi kuralı budur), metin oraya **adsız** gider; öğrenci verisi hiç gitmez:

1. Düz yazı paragraflarını geçici klasörde tek bir `taslak.md` dosyasına al.
2. Ad haritası yaz ve gizle:
   ```bash
   python3 "<skill>/scripts/dis_metin.py" gizle harita.json taslak.md > gizli.md
   ```
   Haritayı sen yazarsın (geçici klasörde): metinde geçen **her** özel ad girer: imza sahibi, öteki öğretim elemanları, dekan ve yardımcıları, üniversite, fakülte dışı kurumlar, yabancı üniversiteler, hitap biçimleri ("… Hocam"). Betik yalnız haritadaki adları tanır; haritada olmayan adı göremez. Bu yüzden `gizli.md`'yi göndermeden önce baştan sona oku; betiğin "göz at" diye listelediği büyük harfli öbeklere bak. Sızıntı varsa haritayı tamamla, yeniden gizle.
3. İstemde şunu söyle: hiçbir sayıyı, tarihi, tırnak içi ifadeyi ve köşeli parantezli yer tutucuyu değiştirme, çıkarma ya da ekleme; yeni bilgi ekleme; yalnız yeniden yazılmış metni ver.
4. Geleni denetle, sonra adları geri aç:
   ```bash
   python3 "<skill>/scripts/dis_metin.py" denetle gizli.md cevap.md
   python3 "<skill>/scripts/dis_metin.py" ac harita.json cevap.md > son.md
   ```
   "HİÇ YOK" ya da "fazladan" çıkan cevap o hâliyle kullanılmaz.
5. Son metni betiğe yerleştir, belgeyi yeniden üret. Geçici dosyalar proje klasörüne konmaz. Raporda metnin hangi araçtan geçtiğini söyle.

## 4. Denetim

```bash
python3 "<skill>/scripts/denetle.py" "<proje>/teslim" --goruntu "<geçici klasör>/denet"
```

- "PDF'te eksik: 0" olmalı. Eksik sözcük çıkarsa çoğunlukla bir tablo gövdesi sayfa sonunda düşmüştür; tablodan önceki paragrafa `keepNext` ver ya da tabloyu `{ butun: true }` yap.
- Sayfa görüntülerine bak: dar sütunda kırılan sözcük, sayfa sonunda yalnız başlık, son sayfada tek satır.
- Şema doğrulaması `docx` skill'inin `validate.py` dosyasını arar; bulamazsa ya da Python sürümü eskiyse o adımı "atlandı" diye bildirir, öteki denetimler sürer.
- **Araçlar yoksa** (LibreOffice, pandoc ya da poppler kurulu değil): betik çalışmaz. O zaman belgeyi ortamın sunduğu yolla PDF'e çevirip sayfalara bak; o da yoksa PDF üretme, yalnız Word'ü teslim et ve kullanıcıya "Word'de açıp tabloların ve sayfa sonlarının düzgün göründüğüne bakın; HUB'a yüklemeden önce Word'den PDF olarak kaydedin" de. Raporda hangi denetimin yapılamadığını yaz.
- Son okuma: belgedeki her sayı `OLGULAR.md`'de var mı; "yapıldı" denen her şey gerçekten kayıtta mı; görevin "İçermesi gereken" alanlarının her birine karşılık var mı.
- `teslim/` içinde yalnız son sürüm kalır: eski tarihli dosya, taslak ve ara çıktı silinir (silmeden önce dosya adlarını kullanıcıya göster).
