# ARDDS · Arayüz Kullanım Kılavuzu

> **Önemli uyarı:** ARDDS bir **tanı aracı değildir** ("Tanı koymaz · Yalnız araştırma amaçlıdır"). Yüzde veya olasılık göstermez, test önermez. Listede olmayan bir hastalık dışlanmış sayılmaz. Tüm hesaplama bilgisayarında yapılır, hasta bilgisi diske yazılmaz. Varsayılan ayarda uygulama internete hiç istek göndermez (tek istisna: bölüm 8'deki isteğe bağlı asistan).

Başlatmak için: `./run.sh`, sonra tarayıcıda **http://localhost:8501** (ayrıntı: `quickstart/HOW_TO_RUN.md`). Ekrandaki İngilizce ifadelerin Türkçe karşılıkları ve sık bulgular listesi: `quickstart/TERIMLER_SOZLUGU.md`.

---

## 1. Ekranın düzeni

| Yer | Ne var |
| --- | --- |
| **Üst başlık** | "Nadir Hastalık Ayırıcı Destek" başlığı ve sağda dil düğmesi (**Türkçe** / **English**). Asistan açıksa yanında **AI asistan** düğmesi de olur |
| **Uyarı şeridi** | Kalıcı uyarı: "Tanı koymaz · Yalnız araştırma amaçlıdır · … klinik karar hekime aittir" |
| **Sol kenar çubuğu** | **Hasta bilgileri** (yaş, cinsiyet) · **Hızlı başlangıç** (**Örnek vakayı yükle** düğmesi ve "Nasıl kullanılır (3 adım)") · **Kırmızı Bayrak Kontrol Listesi** |
| **Sol sütun** | **1** Klinik bulgu ekle · **2** Hastanın bulguları |
| **Sağ sütun** | **3** Aday hastalıklar. Soldaki her değişiklikte hemen güncellenir |
| **En alt** | "Veri kaynağı": ARDDS sürümü ve veri dosyalarının sürüm/SHA-256 bilgisi |

Yaş, cinsiyet veya kırmızı bayrak girdiysen, başlığın altında küçük bir özet şeridi görünür (bulgu sayısı, yaş, cinsiyet, kırmızı bayrak sayısı). Dil değiştirince eklediğin bulgular silinmez.

---

## 2. En hızlı deneme: örnek vaka (10 saniye)

1. Sol kenar çubuğunda **Örnek vakayı yükle** (**Load example case**) düğmesine bas.
2. Profil dolar: `Platyspondyly`, `Mild intellectual disability`, `Cherry red spot of the macula` **var**, `Splenomegaly` **yok**.
3. Sağda **#1 — GM1-gangliosidosis, type III (OMIM:230650)** çıkar. Kartın altında "3 eşleşen · 1 çelişen · 10 kaydedilmemiş" ve sıralama gerekçesi hemen görünür. Başlığa tıklayınca tüm kanıtlar ve `GLB1` gen referansı açılır.

Bu vaka geliştirme (dev) bölmesinden alınmıştır; kilitli test vakası değildir.

---

## 3. Panel 1 · Klinik bulgu ekle

Bulgu eklemenin üç yolu var:

1. **İngilizce arama:** "Klinik bulgu" kutusuna bulguyu yaz (ör. `seizure`, `hypotonia`, `microcephaly`) ve **Enter**'a bas. En çok 10 HPO önerisi çıkar. Eşanlamlıyla eşleştiyse eşleşen metin yanında yazar. Anlamsal arama kuruluysa (`HOW_TO_RUN.md`, bölüm 2b), kelimesi tutmayan ama anlamca yakın terimler de gelir; bunların altında **"anlamca bulundu"** (**"found by meaning"**) yazar. Öneriyi her zaman sen onaylarsın. **Ekle** (**Add**) ile ekle.
2. **Türkçe arama (sık bulgular):** Aynı kutuya Türkçe yaz (ör. `nöbet`, `hipotoni`, `kas güç`). 44 sık bulgudan eşleşenler **"Sık bulgular listesinden"** başlığıyla en üstte çıkar; Türkçe adın altında İngilizce karşılığı yazar. Türkçe karakter şart değil: `nobet` da çalışır. Bu durumda İngilizce HPO önerileri **"Diğer HPO önerileri (N)"** kutusunda kapalı durur.
3. **Sık bulgular listesi:** Arama kutusunun altındaki "ya da" çizgisinden sonra gelen **"Sık bulgulardan seçin"** listesini aç, yazarak süz (ör. `nöb`), seç. Bulgu hemen eklenir ve liste sıfırlanır.

Bulgu eklenince arama kutusu kendiliğinden temizlenir; hemen sonraki bulguyu yazabilirsin.

> Türkçe arama yalnız sözlükteki 44 sık bulguyu tanır. Listede olmayan bulgular için İngilizce terim kullan; karşılıkları `TERIMLER_SOZLUGU.md` dosyasında.

**Hasta bilgileri (isteğe bağlı):** Sol kenar çubuğunun en üstünde yaş ve cinsiyet girebilirsin. Bunlar yalnız bağlam içindir, sıralamada kullanılmaz.

---

## 4. Panel 2 · Hastanın bulguları

Panel başlığında toplam bulgu sayısı ve **Profili temizle** düğmesi, altında **Var · Yok · Bilinmiyor** sayaçları vardır.

Eklenen her bulgu ayrı bir kartta görünür:

- Bulgunun HPO adı ve kimliği (ör. `HP:0001250`). Sık bulgular için altında Türkçe adı da yazar.
- Üç durum düğmesi, tek tıkla değişir:
  - **Var (present):** hastada gözlenen bulgu. Sıralamada kullanılır.
  - **Yok (absent):** bakıldı, bulunmadı. Bu bulguya sahip adaylarda "Çelişen" olarak gösterilir.
  - **Bilinmiyor (unknown):** bakılmadı veya emin değilsin. Hiçbir zaman çelişki sayılmaz.
- Sağ üstte **✕** düğmesi: bulguyu profilden çıkarır.

İpucu: Bakıp bulmadığın bulguları "yok" olarak işaretle. Bu, adayları birbirinden ayırmaya yardım eder.

---

## 5. Panel 3 · Aday hastalıklar

- **En az 2 "var" bulgu gerekir.** Daha azsa "Yetersiz fenotip kanıtı" mesajı, kaç bulgu daha gerektiği ve "2 'var' bulgudan N tanesi girildi" ilerleme satırı görünür.
- 2 veya daha fazla "var" bulguda 8.465 OMIM hastalığı sıralanır ve **en çok 5 aday** (`#1`–`#5`) gösterilir.
- **Aynı düzey uyarısı:** Genel bulgularla (ör. yalnız `seizure` + `microcephaly`) yüzlerce hastalık tam olarak aynı eşleşme düzeyinde kalır. O zaman sarı bir uyarı çıkar ve kart başlığında "N hastalıkla aynı düzeyde" etiketi görünür. Bu durumda gösterilen 5 adayın sırası yalnız OMIM numarasına göredir, anlam taşımaz. Daha özgül bulgular ekleyerek ayır.
- **Sıra değişim etiketleri:** Bir değişiklikten sonra kart başlığında görünür:
  - `↑2` (yeşil) → 2 sıra yükseldi
  - `↓1` (turuncu) → 1 sıra düştü
  - `yeni` / `new` (mavi) → ilk 5'e yeni girdi
- **Aday kartı, kapalıyken de görünenler:**
  1. Sayılar: "3 eşleşen · 1 çelişen · 10 kaydedilmemiş".
  2. **Sıralama gerekçesi:** kaç "var" bulgunun eşleştiği (kaçı birebir, kaçı ilişkili), çelişen bulguların skoru düşürüp düşürmediği (mevcut ayarda düşürmez, yalnız inceleme için listelenir) ve varsa beraberlik notu.
  3. Kısa önizleme: **Eşleşen** bulgular (*birebir* veya *ilişkili* etiketiyle), **Çelişen** bulgular ve **Beklenen, kaydedilmemiş** ilk 3 bulgu, sıklığıyla. Fazlası için "+N tane daha, tüm kanıtlarda" yazar.
- **Kart başlığına tıklayınca (tüm kanıtlar):**
  1. **Eşleşen bulgular:** birebir eşleşme veya ilişkili terim (HPO'da daha genel veya daha özel terim; hangi terimle eşleştiği yazar).
  2. **Çelişen bulgular:** "siz yok işaretlediniz; hastalıkta genellikle bulunur" veya "hastalıkta bu bulgunun olmadığı kayıtlı".
  3. **Kaydedilmemiş hastalık bulguları:** bu hastalıkta sık görülen ama profilde olmayan en çok 10 bulgu, referans sıklığıyla (0–1 arası). Bunlara bakmak adayı güçlendirebilir veya zayıflatabilir.
  4. **İlişkili genler (yalnız referans bilgisi):** gen sembolleri, kaynak (`HPO genes_to_disease.txt`) ve sürüm. Altında sabit not: doğrulanmış test önerisi yoktur.
- Listenin altındaki **"Etiketler ne anlama geliyor?"** düğmesi bu etiketlerin kısa açıklamasını açar.

---

## 6. Kırmızı Bayrak Kontrol Listesi (sol kenar)

Argo Delphi 2025'ten uyarlanmış 6 madde. Başlığın yanında kaç maddenin işaretlendiği yazar (ör. `2 / 6`). İşaretlemek yalnız not tutar; sıralamayı değiştirmez ve hiçbir işlemi engellemez.

---

## 7. Kendi vakanla örnek akış (1 dakika)

1. Arama kutusuna `nöbet` yaz, **Nöbet** (altında *Seizure*) satırında **Ekle**'ye bas.
2. `microcephaly` yaz, **Microcephaly** satırında **Ekle**'ye bas. Sağda 5 aday ve "817 hastalıkla aynı düzeyde" etiketi çıkar.
3. Sık bulgular listesinden **Hipotoni** ve **Serebellar atrofi**'yi seç. Etiketteki sayının küçüldüğünü ve sıra değişim etiketlerini izle.
4. Baktığın ama bulmadığın bir bulguyu (ör. **Hepatomegali**) ekle ve durumunu **Yok** yap.
5. İlk adayın sıralama gerekçesini oku, sonra kartını açıp eşleşen, çelişen ve kaydedilmemiş bulgulara bak.

---

## 8. İsteğe bağlı klinik asistan (varsayılanda kapalı)

ARDDS'nin sıralaması yapay zekâ dil modeli (LLM) **kullanmaz**. Ayrıca, ekrandaki sonucu sade dille açıklayan isteğe bağlı bir asistan vardır. Normal kurulumda **kapalıdır**; kapalıyken ekranda görünmez ve internete istek gitmez.

**Açmak için:** Proje klasöründeki `.env` dosyası Google Gemini'nin **ücretsiz** katmanına göre hazırdır (`gemini-3.5-flash-lite`; eski `gemini-2.5-flash` kullanımdan kalktı ve Google onu bu modele yönlendiriyor).

1. https://aistudio.google.com adresinde Google hesabınla bir **Gemini API anahtarı** oluştur.
2. `.env` dosyasını aç, `OPENAI_API_KEY=` satırında `=` işaretinin hemen sonrasına anahtarı yapıştır ve kaydet. (Değişken adı OpenAI olsa da Gemini anahtarı buraya yazılır; uygulama Gemini'ye OpenAI uyumlu biçimde bağlanır.)
3. `./run.sh` ile uygulamayı yeniden başlat.

Anahtar yalnız bu yerel dosyada durur; sohbete, belgeye yazılmaz, kimseyle paylaşılmaz, teslim paketine girmez. Ücretsiz katmanda Google gönderilen içeriği ürünlerini geliştirmek için kullanabilir; bu yüzden asistana **asla gerçek hasta bilgisi** yazma. Claude (Anthropic) gibi ücretli bir sağlayıcı kullanılacaksa ayarlar `.env.example` dosyasında; açmadan önce aylık maliyet takıma sorulur.

**Açıkken ekran:** Sağda üçüncü bir sütun olarak **Klinik asistan** paneli çıkar. Başlıktaki **Asistanı gizle** / **AI asistan** düğmesiyle kapatıp açabilirsin.

- **Bağlı / Bağlı değil:** Anahtar yoksa "Bağlı değil" yazar. Bu durumda da kural tabanlı uyarılar çalışır.
- **Klinik uyarılar (kural tabanlı):** Modelsiz, sabit kurallarla üretilir. Ör. aynı eşleşme düzeyi, çelişen bulgular, adayda sık görülen ama kaydedilmemiş bulgular, "bilinmiyor"un kanıt sayılmadığı, hiç "yok" bulgu girilmediği, işaretli kırmızı bayraklar. Düzeyleri: **Dikkat**, **Uyarı**, **Not**.
- **Uyarıları AI ile açıkla:** Uyarıları modele sade bir metin olarak yazdırır.
- **Bu oturum hakkında sorun:** Önerilen sorulardan birine tıkla (ör. "1. aday neden ilk sırada?", "İlk iki adayı ne ayırıyor?") veya kendi sorunu yaz. Yanıtın altında **Kaynaklar (N)** listesi olur; her ifadeyi kaynağıyla kontrol et.

**Asistanın sınırları:**
- Sıralamayı değiştiremez; yalnız ekrandaki sonucu okur.
- Tanı, test veya tedavi sorularını modele göndermeden reddeder ("ARDDS güvenlik kuralı").
- Kaynaklarda olmayan atıf ve kimlikleri siler. Yüzde veya olasılık içeren yanıtları göstermez.
- Modele yalnız HPO/OMIM kimlikleri, terim adları, sonuç listesi ve sorun gider. Yaş ve cinsiyet gitmez. Soruya kimlik numarası veya e-posta yazma; böyle bir soru gönderilmez.
- **Profili temizle** sohbeti de siler.
- AI metni hatalı olabilir; karar hekime aittir. Asistan gerçek bir modelle sistematik olarak değerlendirilmemiştir.
