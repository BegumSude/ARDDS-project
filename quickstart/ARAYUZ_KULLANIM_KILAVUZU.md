# ARDDS · Arayüz Kullanım Kılavuzu

> **Önemli uyarı:** ARDDS bir **tanı aracı değildir** ("Tanı koymaz · Yalnız araştırma amaçlıdır"). Yüzde veya olasılık göstermez, test önermez. Listede olmayan bir hastalık dışlanmış sayılmaz. Tüm hesaplama bilgisayarında yapılır, hasta bilgisi diske yazılmaz.

Başlatmak için: `./run.sh`, sonra tarayıcıda **http://localhost:8501** (ayrıntı: `quickstart/HOW_TO_RUN.md`). Ekrandaki İngilizce ifadelerin Türkçe karşılıkları ve sık bulgular listesi: `quickstart/TERIMLER_SOZLUGU.md`.

---

## 1. Ekranın düzeni

| Yer | Ne var |
| --- | --- |
| **Üst şerit** | Kalıcı uyarı ("Not a diagnosis · Research use only") ve sağda dil düğmesi (**🇹🇷 Türkçe'ye geç** / **🇬🇧 Switch to English**) |
| **"Nasıl kullanılır (3 adım)"** | Profil boşken açık duran kısa yardım kutusu; tıklayınca kapanır |
| **Sol kenar çubuğu** | **Örnek vakayı yükle** düğmesi ve Kırmızı Bayrak Kontrol Listesi |
| **Sol sütun** | 1. Klinik bulgu ekle · 2. Hastanın bulguları |
| **Sağ sütun** | 3. Aday hastalıklar. Sol tarafta her değişiklikte hemen güncellenir |
| **En alt** | ARDDS sürümü ve veri dosyalarının sürüm/SHA-256 bilgisi |

Dil değiştirince eklediğin bulgular silinmez.

---

## 2. En hızlı deneme: örnek vaka (10 saniye)

1. Sol kenar çubuğunda **Örnek vakayı yükle** (**Load example case**) düğmesine bas.
2. Profil dolar: `Platyspondyly`, `Mild intellectual disability`, `Cherry red spot of the macula` **var**, `Splenomegaly` **yok**.
3. Sağda **#1 — GM1-gangliosidosis, type III (OMIM:230650)** çıkar. Kartına tıkla: 3 birebir eşleşme, 1 çelişen bulgu (Splenomegaly), kaydedilmemiş bulgular ve `GLB1` gen referansı görünür.

Bu vaka geliştirme (dev) bölmesinden alınmıştır; kilitli test vakası değildir.

---

## 3. Bölüm 1 · Klinik bulgu ekle

Bulgu eklemenin üç yolu var:

1. **İngilizce arama:** Arama kutusuna bulguyu yaz (ör. `seizure`, `hypotonia`, `microcephaly`) ve **Enter**'a bas. En çok 10 HPO önerisi çıkar. Eşanlamlıyla eşleştiyse eşleşen metin yanında yazar. **Ekle** (**Add**) ile ekle.
2. **Türkçe arama (sık bulgular):** Aynı kutuya Türkçe yaz (ör. `nöbet`, `hipotoni`, `kas güç`). 44 sık bulgudan eşleşenler **"Sık bulgular listesinden"** başlığıyla en üstte çıkar. Türkçe karakter şart değil: `nobet` da çalışır. Bu durumda İngilizce HPO önerileri **"Diğer HPO önerileri (N)"** kutusunda kapalı durur.
3. **Sık bulgular listesi:** Arama kutusunun altındaki **"Ya da sık bulgulardan seçin"** listesini aç, yazarak süz (ör. `nöb`), seç. Bulgu hemen eklenir ve liste sıfırlanır.

Bulgu eklenince arama kutusu kendiliğinden temizlenir; hemen sonraki bulguyu yazabilirsin.

> Türkçe arama yalnız sözlükteki 44 sık bulguyu tanır. Listede olmayan bulgular için İngilizce terim kullan; karşılıkları `TERIMLER_SOZLUGU.md` dosyasında.

**Hasta bilgisi (isteğe bağlı):** "Hasta bilgisi" kutusunu açıp yaş ve cinsiyet girebilirsin. Bunlar yalnız bağlam içindir, sıralamada kullanılmaz.

---

## 4. Bölüm 2 · Hastanın bulguları

Eklenen her bulgu ayrı bir kartta görünür. Başlıkta toplam bulgu sayısı, altında `✅ Var · ❌ Yok · ❓ Bilinmiyor` sayaçları ve **Profili temizle** düğmesi vardır.

Her kartta:

- Bulgunun HPO adı ve kimliği (ör. `HP:0001250`). Türkçe arayüzde sık bulgular için Türkçe adı da yazar.
- Üç durum düğmesi, tek tıkla değişir:
  - **✅ Var (present):** hastada gözlenen bulgu. Sıralamada kullanılır.
  - **❌ Yok (absent):** bakıldı, bulunmadı. Bu bulguya sahip adaylar kartında "Çelişen bulgular" altında gösterilir.
  - **❓ Bilinmiyor (unknown):** bakılmadı veya emin değilsin. Hiçbir zaman çelişki sayılmaz.
- Sağ üstte **✕** düğmesi: bulguyu profilden çıkarır.

İpucu: Bakıp bulmadığın bulguları "yok" olarak işaretle. Bu, adayları birbirinden ayırmaya yardım eder.

---

## 5. Bölüm 3 · Aday hastalıklar

- **En az 2 "var" bulgu gerekir.** Daha azsa "Yetersiz fenotip kanıtı" mesajı ve kaç bulgu daha gerektiği yazar.
- 2 veya daha fazla "var" bulguda 8.465 OMIM hastalığı sıralanır ve **en çok 5 aday** (`#1`–`#5`) gösterilir.
- **Aynı düzey uyarısı:** Genel bulgularla (ör. yalnız `seizure` + `microcephaly`) yüzlerce hastalık tam olarak aynı eşleşme düzeyinde kalır. O zaman sarı bir uyarı çıkar ve kart başlığında "N hastalıkla aynı düzeyde" yazar. Bu durumda gösterilen 5 adayın sırası yalnız OMIM numarasına göredir, anlam taşımaz. Daha özgül bulgular ekleyerek ayır.
- **Sıra değişim işaretleri:** Bir değişiklikten sonra kart başlığında görünür:
  - `[↑2]` → 2 sıra yükseldi
  - `[↓1]` → 1 sıra düştü
  - `[yeni]` / `[new]` → ilk 5'e yeni girdi
- **Aday kartı** (başlığa tıkla, varsayılan kapalı):
  1. Üstte özet: "Bulgularınızdan 3 tanesi eşleşiyor · 1 çelişen".
  2. **Eşleşen bulgular:** ✅ *birebir eşleşme* veya 🔗 *ilişkili terim* (HPO'da daha genel veya daha özel terim).
  3. **Çelişen bulgular:** ⚠️ "siz yok işaretlediniz; hastalıkta genellikle bulunur" veya "hastalıkta bu bulgunun olmadığı kayıtlı".
  4. **Kaydedilmemiş hastalık bulguları:** bu hastalıkta sık görülen ama profilde olmayan en çok 10 bulgu, referans sıklığıyla (0–1 arası). Bunlara bakmak adayı güçlendirebilir veya zayıflatabilir.
  5. **İlişkili genler (yalnız referans bilgisi):** gen sembolü, kaynak (`HPO genes_to_disease.txt`) ve sürüm. Altında sabit not: "Doğrulanmış test önerisi yoktur".
- Listenin altındaki **"Etiketler ne anlama geliyor?"** düğmesi bu etiketlerin kısa açıklamasını açar.

---

## 6. Kırmızı Bayrak Kontrol Listesi (sol kenar)

Argo Delphi 2025'ten uyarlanmış 6 madde. İşaretlemek yalnız not tutar; sıralamayı değiştirmez ve hiçbir işlemi engellemez. Altında kaç maddenin işaretlendiği yazar.

---

## 7. Kendi vakanla örnek akış (1 dakika)

1. Arama kutusuna `nöbet` yaz, **Nöbet · Seizure** satırında **Ekle**'ye bas.
2. `microcephaly` yaz, **Microcephaly** satırında **Ekle**'ye bas. Sağda 5 aday ve "817 hastalıkla aynı düzeyde" uyarısı çıkar.
3. Sık bulgular listesinden **Hipotoni** ve **Serebellar atrofi**'yi seç. Uyarıdaki sayının küçüldüğünü ve sıra işaretlerini izle.
4. Baktığın ama bulmadığın bir bulguyu (ör. **Hepatomegali**) ekle ve durumunu **❌ Yok** yap.
5. İlk adayın kartını aç; eşleşen, çelişen ve kaydedilmemiş bulgulara bak.
