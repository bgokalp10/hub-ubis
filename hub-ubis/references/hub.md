# İİBF HUB: site haritası, okuma, yükleme

`https://iibfgorevtakibi.netlify.app/` — İAÜ İİBF dekanlığının görev, belge, tutanak ve izlence takip sitesi (arka uç Supabase). Siteyi dekanlık yönetir ve zaman içinde değiştirir. Aşağıdaki seçiciler ve hatalar tarihleriyle yazıldı: bir adım beklendiği gibi davranmazsa önce sayfayı yeniden oku, eski notu doğru sayma.

## İçindekiler
1. Hesap ve görünürlük
2. Bölümler
3. Sayfayı okuma
4. Görev kartı ve görev penceresi
5. Belge önizleme
6. Yükleme
7. Kapatma
8. Dosya adı ve biçim
9. Öteki modüller

## 1. Hesap ve görünürlük

- Giriş kişiye özel; rol çoğunlukla "Görevli". Hangi hesabın açık olduğu karşılama satırından okunur.
- Bir hesap **başka bir sorumlunun görev listesini göstermez** ve onun yüklediği belgeleri açmaz ("Object not found"). Başka bir öğretim elemanı adına çalışırken o kişinin oturumu gerekir; oturumu o kişi ya da kullanıcı açar.
- Kullanıcıya başkasının HUB özet e-postası iletilmiş olabilir; o e-postadaki kişisel giriş bağlantısına tıklanmaz. O durumda belge hazırlanır, yüklemeyi hesap sahibi yapar.
- Başkasının hesabında yükleme, yalnız o kişinin oturumu açıksa ve kullanıcı yüklemeyi açıkça istediyse yapılır; yüklenen her şey hesap sahibinin adıyla görünür.

## 2. Bölümler (adres çubuğundaki `#…`)

| Bölüm | İçerik |
|---|---|
| `#gundem` | Gündemim: geciken görevlerim, "Sizden düzeltme istenen belgeler" bandı. Üstteki "GECİKEN n kayıt" başkan görünümüdür, başkalarının görevlerini de sayar; kişinin kendi işleri alttaki "Geciken görevlerim". |
| `#benim` | Görevlerim: kişinin bütün görev kartları. |
| `#tumkron` | Bütün görevler zaman sırasıyla; kapananlar dâhil her görev buradan açılır. |
| `#arsiv` | Belge arşivi. Arama `#arsQ`, birim süzgeci `#arsFBirim`. Yükleyenin adı satırda yazar. |
| `#birimsayfasi` | Bölüm/program panosu: programın bu dönemki dersleri, programa bağlı ilanlar (danışma saatleri gibi), programın belgeleri. |
| `#izlence` | Derslerim: izlence görevlerinin asıl izlendiği yer. Yükleme yalnız PDF. |
| `#panorama`, `#rektorluk` | Fakülte geneli ve Rektörlük kaynaklı görevlerin özeti. |
| `#haber` | Duyurular. |
| `#hkds`, `#hkdsrehber` | Hizmet Katkısı aylık öz beyan formu ve kuralları (bkz. 9). |

Karşılama satırı üç sayı verir (ör. "4 geciken · 9 açık görev · 13 gelecek ayda"); raporun girişi için al.

## 3. Sayfayı okuma

- Sayfa betiği `type="module"`; uygulamanın değişkenlerine (`sb`, `duzG`, `acDurum`) `javascript_tool` ile erişilmez. **DOM'dan oku.**
- `javascript_tool` çıktısı ~1000 karakterde kesilir. Uzun metni `window.__x` gibi bir değişkene koy, dilim dilim oku.
- Çıktıda `=` geçerse araç "BLOCKED: Cookie/query string data" döndürür; çıktıdan `=` karakterini ayıkla.
- Oturum başına bir kez açılan "Sizden N belgede düzeltme istendi" penceresi tıklamaları yutar; önce kapat.
- **Onay kutusu sarmalayıcısı (sayfaya ilk dokunuşta kur, her yeniden yüklemede yeniden kur).** Site bazı işlemlerde tarayıcının kendi `confirm()`/`alert()` kutusunu açar (aynı içerikli dosya yükleme, silme, Hizmet Katkısı'nda ayı gönderme, hata iletileri); bu kutu eklentiyi kilitler. Kutuyu açtırmayan, soruyu kaydeden ve **hayır** diyen sarmalayıcı:
  ```js
  window.__kutu = [];
  window.confirm = (m) => { window.__kutu.push('confirm: ' + m); return false; };
  window.alert = (m) => { window.__kutu.push('alert: ' + m); };
  ```
  Bir işlemden sonra `window.__kutu` doluysa site bir şey sormuş ve işlem iptal olmuştur: soruyu kullanıcıya aynen aktar. Kullanıcı "evet" derse yalnız o işlem için `confirm`'i bir kez `true` döndürecek biçimde kur, işlemi yinele, sarmalayıcıyı eski hâline getir.
- Sekme değiştirme: `.tab[data-v="…"]` tıkla. Kartlar `.task`; `#benim` ve `#tumkron` görünümünde kart = `.pill[data-id="ID"]` → `.closest('.task')`.
- Kapanan pencereler (`dialog`) DOM'da kalır. Bir öğeyi `getElementById` ile ararsan **eski görevin** öğesi dönebilir. Her zaman `dialog[open]` içinden ara ve pencere başlığındaki `#ID ` ile doğru görevde olduğunu doğrula.

## 4. Görev kartı ve görev penceresi

Kart metninde: işin adı, son tarih, durum hapı, ortak görevde "✓ Tamamlayanlar (n/19): Ad (tarih)" satırı (✓ yalnız önündeki ada aittir). Pencereyi durum hapına (`.pill`) **gerçek tıklama** açar.

Pencerede okunacak alanlar:
- **Beklenen çıktı** (ör. "hedef listesi [fakülte, ülke, işbirliği türü, durum] + imzalı mutabakat veya görüşme yazısı")
- **İçermesi gereken** (ör. "eylem planı maddesine karşılık gelen faaliyet, tarih, sorumlu, ilerleme yüzdesi")
- Kaynak (Rektörlük/dekanlık), sorumlular, dekan yardımcısı notu, daha önce yüklenen belgeler.

Bu iki alan belgenin iskeletidir: belgede her biri için bir bölüm ya da "bu parça yok, nedeni şu" cümlesi bulunur.

**Düzeltme istekleri:** `[data-duzac]` öğeleri. Program başkanının gündemindeki düzeltme isteği programdaki başka bir hocanın belgesi olabilir; arşivde yükleyenin adına bak, kişiye mal etme.

## 5. Belge önizleme

- Word önizlemesi açık pencere içindeki `iframe`'in `srcdoc`'unda **metin** olarak durur; oradan oku.
- PDF önizlemesi yalnız ekran görüntüsüyle okunur (`computer` → screenshot/zoom).
- Bazı belgelerde önizleme "Object not found" verir; o belge okunamadı diye not et, içeriğini tahmin etme.

## 6. Yükleme

Kullanıcının o oturumdaki açık onayı olmadan yapılmaz. Sırayla:

1. **Dosya:** PDF'i varsa PDF yüklenir; yalnız Word ya da Excel olan belge olduğu gibi (hangi biçimin gideceği onay tablosunda yazar). `file_upload` LibreOffice çıktılarını (sabit bağlantılı dosya) reddedebilir: geçici klasörde aynı adla düz kopya al (`cat "teslim/a.pdf" > "<geçici klasör>/yukle/a.pdf"`), onu yükle, iş bitince kopyayı sil. Kopyayı `teslim/` içine koyma.
2. **Onay kutusu tuzağı:** aynı içerik sistemde varsa site `confirm()` açar. 3. bölümdeki sarmalayıcının kurulu olduğunu doğrula; yüklemeden sonra `window.__kutu`'ya bak.
3. **Göreve belge ekleme:** görev penceresi → `#dBelgeEkle` → `[data-tsyukle]` → dosya girişi `#tsF`, onay `#tsOk`. Girişi **açık pencerenin içinden** al (bkz. 3. bölümdeki eski pencere tuzağı). Yükleme 10+ saniye sürebilir.
4. Büyük sayfada `find` dosya girişini bulamazsa: `body` başına `multiple` bir `input type=file` koy, bütün dosyaları bir kez ona yükle, sonra `DataTransfer` ile uygulamanın girişine aktar.
5. **Not:** kart notu `input.aylikNotIn` + `button[data-aylikgonder]`; pencere notu `#dNot`. Not kısa ve olgusal olur (ne yüklendi, neye dayanıyor, ne eksik). Not metni kullanıcının onayladığı metindir; onaylanmamış not yazılmaz.
6. **Düzeltilmiş belge:** "Düzeltilmiş hâlini yükle" → `#dzF`, `#dzYukle` (9 Kas 2026'da sunucu hatası veriyordu, 13 Kas'ta çalışıyordu).
7. **İzlence:** `[data-izyukle^="DERSKODU"]` → `#iyDosya`, `#iyGonder`; yalnız PDF.
8. **Doğrula:** pencereyi yeniden aç, dosyanın belge listesinde göründüğünü gör. Yanlış göreve giden dosya `[data-tssil]` ile silinir; silme de onay ister.

Bazı tarayıcılar (ör. Brave) siteden `localhost`'a `fetch`'i askıda bırakır; yerel alıcıya POST yöntemi HUB'da çalışmaz.

## 7. Kapatma (yüklemeden ayrı karar)

**Kullanıcı o görev için kapatmayı ayrıca istemedikçe bu bölümdeki hiçbir düğmeye basılmaz.** Kartlarda ve pencerelerde tek tıkla kapatan düğmeler var; ne yaptığını bilmediğin düğmeye, görev listesini okurken de basma.

- Ortak/herkese verilen görev: "✓ Kısmımı tamamladım" (`#dKismimBtn`). Çoğu görevde pencere açmadan **doğrudan** kapatır; önce belgeyi yükle ve notu yaz, sonra bas. "Herkese verilen" görevlerde onay penceresi açılır; Kasım 2026'da bu pencere bir site hatası yüzünden açılmıyordu. Pencere açılmıyorsa sayfanın kodunu yamalama; dur, kullanıcıya söyle: görevi kendisi kapatır ya da hatayı dekanlığa bildirir.
- Bölüm görevi (ör. EK-1): kart "Bölüm Durumları" açar; durumu yalnız bölüm başkanı değiştirir (`select.bmSel` → kanıt metni `#kdMetin`, `#kdTamam`); dosya eklenemez.
- Komite görevi: `#dDurum` + `#dKanit` + `#dKanitFile` + `#dSave`.
- Kısım kapansa da iş "Geciken görevlerim"de görünmeye devam edebilir (öteki sorumlular bekleniyor); bu hata değil.
- Şartı karşılanmayan iş kapatılmaz: toplantı yapılmadıysa şablon, görüşme yoksa durum raporu yüklenir ama kısım açık kalır.

## 8. Dosya adı ve biçim

- Dekanlığın isteği: birim adının ilk kelimesi + konu + tarih (ör. `dijital_tutanak_03-08-2026.pdf`). Program görevlerinde kullanılan kalıp: `<Program_kisa>_<Gorev_konusu>_<GG-AA-YYYY>` (ör. `Isletme_Ingilizce_Ara_Sinav_Basari_Analizi_17-12-2026`, `SBUI_Turkce_Erken_Uyari_Listesi_13-11-2026`). Türkçe karakter ve boşluk kullanma.
- Tutanaklar İAÜ_FR01 formundadır.
- Sitenin yapay zekâ incelemesi her çalıştırmada farklı küçük bulgu üretir; puan kovalamak döngüye sokar, bir turdan sonra dur.

## 9. Öteki modüller

- **Hizmet Katkısı (`#hkds`):** her ay doldurulan öz beyan (toplantı, kalite, eğitimi geliştirme, topluma katkı). Saat ve katılım kişinin beyanıdır: kayıttan çıkan taslağı tablo olarak sun, saatleri ve katılımı kişiye sor, onaysız girme ve "Ayı gönder"e basma (ayı kilitler). Son giriş ayın son günü 17.00. Seçiciler: ay `#hkAy`, satır `[data-hkekle="faaliyetId"]` → `tr[data-hkyeni]` içinde `[data-hky=rol|tarih|adet|saat|aciklama]` → `[data-hkyok]`, gönderme `#hkGonder`. Sayfa hata için `alert()`, silme/gönderme için `confirm()` kullanır.
- **Site içi mesaj:** `#mesajBtn` → "+ Yeni" → `#myKisi`, `#myMetin`, `#myGonder`. Mesaj göndermek ayrıca onay ister.
