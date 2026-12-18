# hub-ubis

Claude için fakülte görev belgeleri skill'i. İstanbul Aydın Üniversitesi İktisadi ve İdari Bilimler Fakültesinin görev takip sitesindeki (HUB) görevlerinizi okur. Gereken verileri UBİS, EBS ve HUB arşivinden alır. Her görev için Word ve PDF belgesi hazırlar. Siz onay verirseniz belgeyi HUB'a yükler.

Fakültedeki her öğretim elemanı kendi hesabıyla kullanabilir. Program başkanı, bölüm sorumlusu, komite üyesi veya yalnızca kendi dersleriyle ilgili görevi olan kişiler kullanabilir.

## Ne yapar

1. HUB'daki görevlerinizi okur. İşin adını, son tarihi, beklenen çıktıyı ve düzeltilmesi istenen belgeleri belirler.
2. Her görev için gereken verilerin bulunup bulunmadığına bakar. Veriler varsa belgeyi hazırlar. Bir parça eksikse eksik parçanın adını söyler. Hiç veri yoksa belgeyi yazmaz.
3. Verileri sizin açık oturumunuzdan alır. UBİS'teki program ve ders ekranlarını, EBS'teki ders bilgilerini ve programınızın daha önce HUB'a yüklediği belgeleri kullanır.
4. Belgeyi Word ve PDF olarak hazırlar. Sayıları verilerle karşılaştırır. Sayfa düzenini kontrol eder.
5. Size tek bir tablo sunar. Hangi işin hazır olduğunu ve hangi işte neyin eksik olduğunu gösterir.
6. Siz "yükle" derseniz hangi dosyanın hangi göreve yükleneceğini gösterir. Ardından dosyaları yükler.

## Hazırladığı belge türleri

- Ara sınav başarı analizi, erken uyarı listesi
- Danışman atamaları ve öğrenci dağılımı, yatay geçiş inceleme raporu
- Uluslararası anlaşmalar ve ortak etkinlikler raporu, iş birliği hedef listesi
- Danışma saatleri çizelgesi
- Ders tanıtım formu taslağı
- Durum notları ve planlar: sektör iş birliği, seminer, mezun ilişkileri, iyileştirme eylem planı gibi
- Toplantı gündemi, tutanak ve karar takip şablonları

## Yapmadıkları

- Şifrenizi girmez. HUB'a ve UBİS'e siz giriş yaparsınız.
- UBİS'te ve EBS'te hiçbir formu kaydetmez. Doldurulması gereken formun taslağını Word olarak hazırlar. Formu siz doldurursunuz.
- Siz açıkça istemeden dosya indirmez, HUB'a belge yüklemez, göreve not yazmaz, görevi kapatmaz.
- Öğrenci adını ve numarasını hiçbir dosyaya eklemez.
- Kayıtlarda bulunmayan bir faaliyeti yapılmış gibi göstermez. Önerileri "öneri" olarak sunar.

Belge sizin imzanızla dekanlığa gönderilir. Yüklemeden önce belgeyi okuyun.

## Gerekenler

- Claude masaüstü uygulaması ya da Claude Code.
- Claude in Chrome eklentisi. Bu eklenti, HUB'ı ve UBİS'i tarayıcıdan okumasını sağlar. Eklenti olmadan da çalışır. Görev metnini ve gereken tabloyu konuşmaya yapıştırırsınız. Yüklemeyi kendiniz yaparsınız.
- HUB ve UBİS hesabınız.

## Kurulum

### Claude masaüstü ve claude.ai

1. Size gönderilen `hub-ubis.zip` dosyasını bilgisayarınıza kaydedin.
2. Claude'da Ayarlar içindeki Skills bölümünü açın ve zip dosyasını yükleyin.

Menü adları sürüme göre değişebilir. Güncellemek için yeni zip'i aynı yerden yeniden yüklemeniz yeterlidir.

### Claude Code

```bash
git clone https://github.com/bgokalp10/hub-ubis.git
cp -r hub-ubis/hub-ubis ~/.claude/skills/
```

Depo özeldir. Erişim için depo sahibinden davet isteyin.

## Kullanım

1. Tarayıcınızdan HUB'a ve UBİS'e giriş yapın. Sekmeleri açık bırakın.
2. Claude'a şunlardan birini yazın:
   - "HUB'daki geciken görevlerime bak, yapabildiklerinin dosyasını hazırla"
   - "Ara sınav başarı analizini hazırla"
   - "Danışma saatleri çizelgesini hazırla"
   - "Dün hazırladığımız dosyaları HUB'a yükle"
3. Skill adınızı, unvanınızı ve programınızı ekrandan okur. Bu bilgileri okuyamazsa size sorar.

Dosyalar varsayılan olarak Belgeler klasörünüzdeki `HUB_Isleri` içinde bulunur. Her ay için ayrı bir klasör kullanılır. Başka bir klasör istiyorsanız söyleyin.

## Sınırlar

- Görebildiği veriler sizin yetkinize bağlıdır. Program genelindeki tablolar program başkanının hesabında görünür. Ders notlarını yalnızca dersi veren kişi görür.
- HUB ve UBİS değiştiğinde skill'in site bilgileri eski kalabilir. Skill, beklemediği bir ekranla karşılaşırsa durur ve size bilgi verir.
- Bu ilk sürümdür. Kasım ve Aralık 2026'da iki programın görevleri hazırlanırken kullanılan yöntemlerden derlendi. Skill olarak henüz geniş kullanımda sınanmadı.
- Sorunlarınızı ve önerilerinizi depo sahibine yazın.

## Depo düzeni

| Yol | İçerik |
| --- | --- |
| `hub-ubis/SKILL.md` | İş akışı ve değişmez kurallar |
| `hub-ubis/references/` | HUB haritası, UBİS ekranları, iş türleri, belge biçimi |
| `hub-ubis/scripts/` | Proje klasörü oluşturma, Word yardımcıları, belge kontrolü, ad gizleme |