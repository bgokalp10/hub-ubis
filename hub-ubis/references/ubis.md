# UBİS ve EBS: veri kaynakları

UBİS (`https://ubis.aydin.edu.tr/`) öğretim elemanının kendi oturumuyla açılır; ekranlar o kişinin yetkisine göre veri gösterir. Bu yüzden aşağıdaki ekranların hepsi her kullanıcıda görünmez: program başkanı program geneli ekranları görür, dersi veren yalnız kendi derslerini. Menüde olmayan ekran için kullanıcıya "bu ekran sizin hesabınızda yok" de; başka yoldan ulaşmaya çalışma. EBS (`ebs.aydin.edu.tr`) herkese açık ders bilgi paketidir.

## Oturum ve çalışma biçimi

- Oturumu kullanıcı açar; şifre girilmez. Oturum bir süre sonra zaman aşımına uğrar.
- **Tek istek, yavaş.** Üç eşzamanlı sayfa isteği oturumu düşürdü (17 Ara 2026). Sayfa içi `fetch` ile toplu çekerken sırayla git, istekler arasında kısa bekleme koy.
- Oturum düşünce sayfa sürekli "oturum sonlandırıldı" onay kutusu açar ve sekmede JS çalışmaz. Zorlamadan dur; yeniden girişi kullanıcı yapar.
- **Salt okuma.** Hiçbir form kaydedilmez; "Kaydet" düğmelerine basılmaz. Adres çubuğundaki kimlik parametrelerini (`OgrID`, `SID` gibi) değiştirerek başkasının verisine ulaşmaya çalışılmaz; yalnız ekranın kendi bağlantıları izlenir.
- Öğrenci adı ve numarası sayfada görünür ama **dosyaya alınmaz**: satırları toplarken bu sütunları at.

## Ekranlar

Adresler `https://ubis.aydin.edu.tr/` sonrasına eklenir.

| Ekran | Adres | Ne verir | Sınırı |
|---|---|---|---|
| Uluslararası Akademik İlişkiler, kurum listesi | `?Pointer=Uai&Page=Activities&Manage=1&SubPage=institutionlistacademicstaff` | Fakülte + bölüm süzgeciyle programla ilişkilendirilen kurumlar: kıta, ülke, şehir, tür (MoU, niyet mektubu, Erasmus+), işbirliği alanı, durum, bitiş tarihi | Pasif kayıtta bitiş `01.01.1970` = tarih girilmemiş. Hazırlık aşamasındaki (imzalanmamış) anlaşmalar burada tutulmaz. |
| Kurum ayrıntısı | `?Pointer=Uai&Page=institutions&SubPage=institutionDetails&Manage=1&From=academicStaff&IID=…` | Anlaşma başlangıç/bitiş, etkinlik kayıtları, etkin dönem değişim başvuruları (alan program bazında) | Etkinlik açıklamalarında program adı çoğu zaman geçmez; etkinliği yürüten kişinin bölümü yazmaz. |
| İmzalı anlaşma dosyası | Kurum ayrıntısında anlaşma satırındaki "Preview" → `?Pointer=Uai&Page=Agreements&SubPage=Downloader&Manage=1&AID=…` | Taranmış anlaşma PDF'i (indirme onayı ister) | Metin katmanı yok; kurum adını ve imzaları görüntüden doğrula (tesseract ya da gözle). Bir kurumda birden çok dosya olabilir; en yeni kaydı al. |
| Başarı Takibi | `?Pointer=Abis&Page=Danismanlik&SubPage=BasariTakibi` | Fakülte + bölüm süzgeciyle programın bütün öğrencileri: giriş yılı, durum, sınıf, danışman, devamsız / sınırda / başarısız ders sayısı, şartlı, GNO | "Devamsız" ve "sınırda" eşiği ekranda yazmaz. Yoklaması sisteme işlenmeyen derste devamsızlık görünmez. Uyruk alanı yok (uluslararası öğrenci sayısı buradan çıkmaz). Hazırlık öğrencilerinde danışman ve göstergeler boş. |
| Sınav Sonuç Listeleri | `?Pointer=Abis&Page=Listeler&SubPage=SinavSonucListeleri` → ders seçimi → `…SubPage=SinavSonucListesi2&…` | Öğretim elemanının **yalnız kendi derslerinin** kısa sınav / ara sınav / final notları ("X" = girmedi) | Program başkanı öteki derslerin notunu göremez. Program geneli ara sınav analizi için öteki derslerin listesi dersi verenlerden istenir. |
| Başarı Analizi | `?Pointer=Abis&Page=BasariAnaliz&SubPage=Analiz` (+ `&DersID=…`) | Kişinin kendi dersleri için not dağılımı | Yalnız kendi dersleri. |
| Ders Tanıtım Formları | `?Pointer=Abis&Page=DersTanim&SubPage=Main` | Kişinin o dönemki dersleri; her ders için Türkçe ve İngilizce form ("Doldur") | Formlar eski kayıttan yarı dolu gelir. Form açılır, içerik okunur, **kaydedilmez**. |
| U.A.İ. koordinatör sayfası | `?Pointer=Uai&Page=Koordinator&Manage=1` | Koordinatör görünümü (yetkisi olan hesapta) | |

Adresi kayıtlı olmayan, menüden açılan ekranlar (Kasım 2026'da kullanıldı; adresi ilk kullanımda bu tabloya ekle):

| Ekran (menü yolu) | Ne verir |
|---|---|
| Danışmanlık → Aktif Bölüm Öğrencileri | Programın aktif öğrencileri: sınıf, giriş yılı |
| Danışmanlık → Danışman Atama | Öğrenci başına danışman; atanmamışlar |
| Danışmanlık → Pasif Bölüm Öğrencileri | Ayrılanlar: neden (kendi isteği, yatay geçiş) ve tarih |
| Yatay Geçiş Başvuruları | Programa gelen başvurular: türü, tarihi, komisyon durumu |
| Derslerim | Kişinin o dönemki dersleri (kod, ad, saat) |

Danışman atamaları ve sınıf dağılımı Başarı Takibi ekranından da türetilebilir.

## Veriyi sayfadan dosyaya geçirme

1. Sayfanın kendi süzgeçlerini kullan (fakülte, bölüm), tabloyu DOM'dan oku. Ayrıntı sayfaları gerekiyorsa sayfa içi `fetch` ile **tek tek** çek, gelen HTML'i `DOMParser` ile ayrıştır.
2. Satırları sayfada bir diziye topla; ad ve numara sütunlarını alma.
3. Küçük veri (kabaca 20 bin karaktere kadar; yirmi dilimde okunur): `window.__x`'e JSON olarak koy, dilim dilim oku, `veri/` altına yaz. Daha büyük veri ya da dosyalar (PDF gibi): sayfada tek bir CSV ya da zip `Blob`'u oluşturup indir (tek dosya, tarayıcının "birden çok dosya indirilsin mi" sorusunu açmaz). **İndirme kullanıcının onayını ister**; dosya adı, kaynağı ve boyutunu söyleyerek sor.
4. İndirilen dosya İndirilenler'e düşer: bütünlüğünü sına (`unzip -t`, satır sayısı), proje `veri/` ya da `teslim/` klasörüne taşı, İndirilenler'deki kopyayı sil.
5. Satır düzeyindeki ham veri (ad ve numara olmasa da sınıf, giriş yılı, danışman, not birleşimi küçük grupta kişiyi tanıtabilir) yalnız `veri/` içinde durur: `teslim/`'e, dış modele, e-postaya, HUB'a gitmez. Belgede kırılım tek bir öğrenciyi gösterecek kadar küçülüyorsa grupları birleştir.
6. Dosya adı: `<konu>_ubis_<YYYY-AA-GG>.csv`. `OLGULAR.md`'ye ekranı, süzgeci, tarihi ve satır sayısını yaz; satır sayısını betikte `assert` ile sabitle.

## Uyarı düzeyi ölçütü (Başarı Takibi'nden)

İki programda aynı ölçüt kullanıldı; kurumun yazılı eşiği değildir, belgede böyle söylenir ve "bölüm kurulunda değiştirilebilir" denir:

- **Kırmızı:** 10+ başarısız ders ya da 3+ devamsız ders
- **Turuncu:** 5+ başarısız ders ya da 1+ devamsız ders ya da 3+ sınırda ders
- **Sarı:** 1+ sınırda ders ya da 1+ başarısız ders ya da GNO 2,00 altı (GNO oluşmuşsa)
- Hazırlık öğrencileri (sınıf 0) değerlendirme dışı.

## EBS

- Programın dersleri, amaç, içerik, haftalık konular, öğrenme çıktıları, ölçme-değerlendirme, kaynaklar; Türkçe ve İngilizce.
- Cloudflare otomatik tarayıcıyı engeller. Çalışan yol: kullanıcının tarayıcısındaki EBS sekmesinin içinden sayfa içi `fetch` (dil `setLang.iau?Lang=`), yavaş, deneme sınırıyla. Engel ya da doğrulama sayfası çıkarsa dur; doğrulama aşılmaz.
- Kullanıcının elinde daha önce alınmış bir EBS dökümü varsa (dosya olarak verirse) güncellik önemli olmayan işlerde ondan okunabilir; güncellik önemliyse (ders tanıtım formu gibi) o dersin sayfası yeniden okunur ve tarihi yazılır.
- UBİS'teki ders tanıtım formu ile EBS kaydı uyuşmayabilir; hangisinin geçerli olduğuna dersin hocası karar verir, taslak ikisini de gösterir.
