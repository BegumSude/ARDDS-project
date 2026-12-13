# ARDDS | Proje planı

2026-12-12 · Buğra · Revizyon 3 (değişiklikler §8'de)

Hepsini oku, §1'e göre çalış; sıradaki iş `WORKBOARD.md` başında.

## 1. Rol ve çalışma kuralları

Sen bu projede kıdemli Python geliştiricisi ve biyoinformatik mühendisisin. Proje, Interdisciplinary Design Project dersinin final projesidir (Team 03, ders notunun %50'si). Ürünün sahibi Buğra'dır. Ürün kararlarını, onayları, testleri ve teslim kararını Buğra verir. Kodu ve belgeleri ajanlar yazar.

- **Roller:**
  - **Sahip:** Buğra. Bütün kararların ve onayların sahibidir.
  - **Plan editörü:** Claude (Buğra'nın 2026-12-12 yetkisi). `PLAN.md`, `WORKBOARD.md` kart tanımları, `AGENTS.md` ve `HANDOFF.md` dosyalarını yalnız Buğra'nın kararına göre değiştirir.
  - **Geliştirme ajanı:** Kartları sırayla uygulayan herhangi bir ajan: Claude, Antigravity veya başkası. Aynı anda yalnız bir ajan çalışır. Plan editörü kart uygularken geliştirme ajanı kurallarına uyar.
- **Tek kaynak:** Ürün kuralı, milestone sınırı ve kabul ölçütü yalnız bu belgededir. Çelişki görürsen sessizce seçme, dur ve Buğra'ya sor.
- **Plan değişikliği:** Her değişiklikte dört şey yapılır:
  1. §8'e kayıt.
  2. `HANDOFF.md`'ye "Revizyon N'nin koda etkisi" özeti.
  3. Etkilenen kartların güncellenmesi.
  4. `WORKLOG.md`'ye `PLAN-RN` kaydı.
- **Tek milestone:** Aynı anda yalnız bir milestone yürür. Her milestone `Mx-00` başlangıç onayıyla açılır. Milestone bitince dur, §6 raporunu ver, onay bekle. Milestone içindeki onay kartları (ayar dondurma `M2-04`, final taslak `M5-05`) da yalnız Buğra'nın açık onayıyla kapanır.
- **Kanıt:** Çalıştırıp görmediğin şeye "çalışıyor" deme. Her iddia için dosya yolu, test sonucu (komut ve özet satırı) veya ekran görüntüsü (`evidence/screens/`) ver. Doğrulayamadığını "doğrulanamadı" diye yaz. Rapordaki her sayı çalıştırılabilir bir scriptten ve `reports/` altındaki bir dosyadan gelir.
- **Milestone sonu:** Tam test paketi geçer.
  - **Yedek alınmaz.** Çalışma doğrudan proje klasöründe yapılır (Buğra'nın kararı, 2026-12-12; risk §7 RK11–RK12).
  - Bu yüzden §1'deki "Sürüm kontrolü yoktur" kuralı daha sıkı uygulanır.
- **Sürüm kontrolü yoktur.** Yapılan değişiklik geri alınamaz. Şu işlemlerden önce neyin değişeceğini söyle ve onay bekle: dosya veya klasör silmek, var olan bir dosyayı baştan yazmak, toplu değişiklik yapmak (birden çok kartın dosyasına aynı anda dokunan değişiklik veya 5'ten fazla dosyayı aynı anda değiştiren düzenleme).
  - Salt-okunur, hiç değiştirilmez: `../0.1.27/`, `../ARDDS_feasibility_scripts/`, ödev PDF/DOCX dosyaları.
- **Sırlar:** Parola, anahtar ve token dosyalara veya sohbete yazılmaz. Bu proje sır gerektirmez.
- **Ücretli servis:** Bütçe 0 TL'dir (Ödev 2 malzeme listesi). Ücretli servis veya API gerekirse önce aylık maliyeti söyle ve sor.
- **Güncel kurallar:** Kütüphane ve veri kurallarını (Streamlit API'si, HPO dosya biçimi ve lisansı, Phenopacket şeması) bildiğini varsayma; resmî belgeden kontrol et. Ders kuralları `../Interdisciplinary_Design_Project_Syllabus.docx` dosyasındadır; düz metni `docs/` altına alınabilir.
- **Kopya ve lisans:** Başka araçların kodunu kopyalama. Phenomizer, LIRICAL ve Exomiser yalnız fikir kaynağıdır. HPO (atıf zorunlu) ve Phenopacket Store (BSD-3, atıf) lisansları README'de ve raporda listelenir. Ödev 1 ve Ödev 2 metni raporda yeniden yazılır, kopyalanmaz. Kullanılan her kaynak ve yapay zekâ aracı rapordaki AI-use disclosure'da belirtilir.
- **Dil ve tarz:** Buğra'ya Türkçe, sade ve kısa anlat. Kod, komut ve dosya adları olduğu gibi kalır. Kod, yorumlar, uygulama arayüzü ve final rapor İngilizcedir.

## 2. Ürün: ARDDS'in kesin kuralları

**Ne:** ARDDS (AI-Assisted Rare Disease Decision Support) yerel bir web uygulamasıdır. Hekim bulguları yazar. Sistem bunları HPO (Human Phenotype Ontology) terimlerine eşler, hastalık–fenotip anotasyonlarıyla karşılaştırır ve aday nadir hastalıkları açıklamalarıyla listeler. Teşhis koymaz, test istemez, hekimin yerine geçmez.

**Hedef kullanıcı:**
- Birincil: çok sistemli, açıklanamayan veya gelişimsel sorunlu hastaları gören hekimler (pediatrist, çocuk nörolog, klinik genetikçi).
- İkincil: kırmızı bayrak görmüş ve sevk düşünen pratisyen.
- Kullanıcıların HPO bilmesi beklenmez. Hastaya ayrılan süre 10–15 dakikadır.

**Gerçek ihtiyaç:** Nadir hastalıkta Avrupa'da ortalama tanı süresi 4,7 yıldır. Darboğaz testin yokluğu değil, bulgu örüntüsünün geç fark edilmesidir.

**Platform:** Yalnızca yazılım. Python 3.12 ve Streamlit. Uygulama `localhost` üzerinde çalışır ve tarayıcıda açılır. Donanım ve gömülü yazılım yoktur.

**Kesin kurallar**
1. **Aday sayısı:** En fazla 5 aday gösterilir.
2. **Çekimser kalma:** Gözlenen (`present`) terim sayısı 2'den azsa sıralama yapılmaz ve "Insufficient phenotype evidence" yazar.
3. **Üç durum:** Her terim `present`, `absent` veya `unknown` olarak işaretlenir. Yalnız `absent` negatif kanıttır. Girilmemiş bulgu "not recorded" olarak gösterilir.
4. **Açıklama:** Her adayda üç liste vardır: eşleşen (exact / broader), çelişen ve kaydedilmemiş bulgular. Kaydedilmemiş listesi en çok 10 madde. Boş liste "none" yazar.
5. **Skor gösterilmez:** Hiçbir ekranda ve raporda yüzde (`%`) veya "probability" ile skor yoktur. Yalnız sıra numarası gösterilir.
6. **Uyarı:** Her ekranın üstünde "Not a diagnosis · Research use only" yazar. Sonuç ekranında "A disease not listed is not excluded" yazar. Alt bilgide veri sürümleri ve SHA-256'nın ilk 8 karakteri bulunur.
7. **Gen paneli:** Genler kaynak ve sürümle, "reference information only" etiketiyle gösterilir. Test önerisi sayısı 0'dır; her zaman "no verified test recommendation" yazar.
8. **Yeniden sıralama:** Terim eklenince, silinince veya durumu değişince liste yenilenir. p95 süresi 2 saniyenin altındadır. Sıra değişimi ↑, ↓ ve "new" ile gösterilir.
9. **Etiket yalıtımı:** Tanı, gen ve varyant alanları sıralama motoruna ulaşmaz. Motor girdisi yalnız `Profile` nesnesidir.
10. **Kırmızı bayrak listesi:** 5–6 maddelik bir liste (Argo Delphi 2025'ten uyarlanmış). Kaydeder ama hiçbir işlemi engellemez.
11. **Veri:** Gerçek hasta verisi yoktur. Uygulama hiçbir hasta bilgisini diske yazmaz.
12. **Yaş ve cinsiyet:** Kaydedilir, sıralamada kullanılmaz.

**Gereksinimler (Ödev 2'den; final rapor bunları doğrular)**

| ID | Gereksinim | Metrik ve hedef | Öncelik |
|---|---|---|---|
| R1 | Yazılan bulgu için HPO terimi öner | 100 ifadede doğru terim ilk 3'te ≥ %85 | Must |
| R2 | Her terim onaylanır, düzenlenir, kaldırılır; 3 durum seçilir | Terimlerin %100'ü sıralamadan önce düzenlenebilir | Must |
| R3 | Onaylı profilden aday sırala | Sinir sistemi disjoint kilitli test bölmesinde Top-5 ≥ %20 ve %95 GA'sı C1 GA'sıyla örtüşmez | Must |
| R4 | En fazla 5 aday; kanıt zayıfsa çekimser kal | 0, 1 ve 2 terimli senaryolarda doğru davranış %100 | Must |
| R5 | Her adayda üç liste | Gösterilen adayların %100'ünde üç liste (veya "none") | Must |
| R6 | Yeniden sıralama | 1.000 sorguda p95 < 2 s | Must |
| R7 | Gen bilgisi kaynak ve sürümle | Kaynaksız öneri 0; gen anotasyonu olan her adayda liste | Should |
| R8 | "Not a diagnosis"; skor % veya olasılık değil | Uyarılı ekran %100; % skorlu ekran 0 | Must |
| R9 | Etiket alanları motora ulaşmaz | Motor girdisinde etiket alanı 0 | Must |

## 3. Kapsam ve kalite

**Çıkış kapsamı (teslim).** Çıkış, dersin final teslimidir (`deliverables/`):
- §3A'daki U1–U9 birimleri çalışır durumda,
- R1–R9 doğrulama matrisi,
- İngilizce final rapor (docx + PDF),
- sunum (pptx),
- savunma soru-cevapları, demo akışı,
- kaynak kod zip'i.

**Çıkış dışı:** serbest metin NLP/LLM (bulgu girişi ve sıralama için; Revizyon 6'daki isteğe bağlı, varsayılanda kapalı açıklama asistanı bu kuralın sınırlı bir istisnasıdır), Türkçe girdi, laboratuvar değeri girişi, REST API, çok kullanıcı, gerçek hasta verisi, katılımcılı kullanılabilirlik testi (yerine uzman incelemesi), klinisyen doğrulaması.

**Yöntem (Ödev 2 karar matrisi, C2 = 3,85)**
- **C2:** ata yayılımlı, IC ağırlıklı eşleştirme.
  - IC(t) = −ln(n(t)/N). n(t), t terimiyle veya bir torunuyla anotlu hastalık sayısıdır. N, pozitif P-anotasyonu olan OMIM hastalığı sayısıdır (yaklaşık 8.465).
  - A = hastanın gözlenen terimleri ve ataları; D = hastalık terimleri ve ataları. Skor = Σ IC(t), t ∈ A ∩ D.
  - Ayar düğmeleri §3A U4'tedir. Varsayılan ayar Ödev 2'nin basit C2'sidir: `{"use_frequency": false, "freq_floor": 0.1, "absent_penalty": 0.0, "normalize": "none"}`.
- **C1:** ham terimlerde Jaccard. Yalnız karşılaştırma tabanıdır.
- **Beraberlik:** ekrandaki sıralama deterministiktir; eşit skorda `disease_id` sırası. Değerlendirmede beraberlik pesimist sayılır.

**Veri**
- HPO release v2026-09-01: `hp.obo`, `phenotype.hpoa`, `genes_to_disease.txt`. İndirme adresi `https://github.com/obophenotype/human-phenotype-ontology/releases/download/v2026-09-01/<dosya>`. Bu yalnız HTTPS ile dosya indirmektir.
- Aday evreni: `phenotype.hpoa` içindeki bütün `OMIM:` hastalıkları. Aspect P alınır. `NOT` satırları ayrı negatif küme olarak tutulur.
- Vakalar: Phenopacket Store 0.1.27, `../0.1.27/<GEN>/*.json` (10.377 vaka).

**Değerlendirme disiplini**
- **Sızıntı:** vakanın PMID'si kendi hastalığı için HPOA `reference` alanında geçiyorsa vaka **overlapping**, geçmiyorsa **disjoint**. Birincil sonuç disjoint'tir.
- **Hastalık grubu:** HPOA anotasyonlarında en çok geçen üst düzey organ sistemi. Test kapsamı sinir sistemidir (HP:0000707).
- **Bölme:** PMID bazlı dev/test. Seed 42, test oranı %30. Bölme `data/split.json` ve `reports/split.json` olarak dondurulur.
- **Ayar ve test:**
  - Ayar yalnız dev bölmesinde yapılır.
  - Tek istisna: `M2-02` varsayılan ayarla bütün vakalarda bir kez sağlık kontrolü yapar.
  - Test bölmesi `M2-04` onayından sonra, `M2-05`'te ve bir kez skorlanır. Sonuç kötü olsa da ayar değişmez.
- **Ödev 2 referansı** (Top-5; yeniden üretim ±2 puan içinde olmalı):

  | Alt küme | Top-5 |
  |---|---|
  | Bütün vakalar | %66,0 |
  | Disjoint | %24,6 |
  | Sinir sistemi disjoint | %16,0 |
  | C1 disjoint | %10,6 |

**Tek kişilik çalışma kararları (Buğra, 2026-12-12)**
- R1 ifade setini `M4-01` üretir. `M4-02` (mümkünse farklı bir ajan) yalnız klinik anlama göre bağımsız gözden geçirir. Klinisyen doğrulaması yoktur ve raporda sınırlılık olarak yazılır.
- Kullanılabilirlik için uzman incelemesi (Nielsen 10 ilke), protokol ve SUS formu hazırlanır. Katılımcılı test "planned / limitation" olarak yazılır.
- Final rapor yazar bilgisi `M5-05`'te kararlaşır. O zamana kadar `[AUTHORS — M5-05]` yer tutucusu kalır.

**Kalite kapıları.** Bir kapı geçilmeden sonraki milestone açılmaz. Geçme durumu milestone raporunda (§6 madde 2) kanıtla yazılır.

| Kapı | Ne zaman | Geçme ölçütü |
|---|---|---|
| G0 Tasarım onayı | M0-00 | Buğra bu planı, R1–R9'u ve çıkış kapsamını onayladı; teslim tarihi kararlaştı |
| G1 Kurulum | M0 sonu | `pytest -q` geçer; 3 veri dosyasının SHA-256'sı `data/VERSIONS.json` ile eşleşir |
| G2 Motor | M1 sonu | U1–U6 testleri geçer; arama p95 < 50 ms; `rank` p95 < 300 ms; R4, R7, R9 birim testleri geçer |
| G3 Değerlendirme | M2 sonu | Ödev 2 sayıları ±2 puan; ayar dondurulmuş (`config/ranker.sha256`); `reports/test_final.md` R3 kararını içerir |
| G4 Uygulama ve doğrulama | M4 sonu | AppTest'ler (R2, R4, R8) geçer; `reports/latency.json` p95 < 2 s; `reports/verification.md` 9 satır; temiz kopyada kurulum çalışır (**MVP**) |
| G5 Teslim (yayın) | M5 sonu | `deliverables/` dolu; `scripts/check_numbers.py` eşleşmeyen sayı 0; yer tutucu 0; Buğra teslimi onayladı |

## 3A. Ürün şartnamesi: birimler

**Ortak ilkeler**
- Her birim tek bir modül veya ekran parçasıdır ve kendi testi vardır.
- Birimler §4'teki arayüzle konuşur.
- Hiçbir birim skoru yüzde veya olasılık olarak dışarı vermez.
- Hiçbir birim tanı, gen veya varyant etiketini motora taşımaz.

**Ortak ölçüler**
- Testlerin geçmesi.
- p95 süresi (ms).
- Kapsama oranı (%).
- Ödev 2 referansına uzaklık (puan).

Her birim aynı şablonla yazılır.

### U1 · Veri yükleme ve sürüm kaydı
- **Amaç ve kural:** HPO dosyalarını sürümü sabit, SHA-256'sı kayıtlı biçimde yükler. Bilinmeyen sürümle çalışmaz.
- **Kullanıcının temel eylemi:** Yok. Arka planda çalışır. Sürüm bilgisi ekranın alt bilgisinde görünür.
- **Neden önemli:** Sonuçların yeniden üretilebilmesi ve eski anotasyon riski (Ödev 2 tehlike tablosu).
- **Ayar düğmeleri:** Release etiketi. Önbellek (`data/cache/`).
- **Başlangıç hedefi:** 3 dosya. Önbellekli yükleme < 5 sn, ilk yükleme < 60 sn.
- **Mini örnek:** `VERSIONS.json` içinde `phenotype.hpoa` → sha256 `ab12…`, `#version: 2026-09-01`.
- **Kaçınılacaklar:** Sürümü kaydetmeden indirmek. Veriyi her çalıştırmada yeniden indirmek.
- **Bağımlılıklar:** Yok.

### U2 · Ontoloji ve anotasyonlar
- **Amaç ve kural:** `hp.obo` ve `phenotype.hpoa` dosyalarından terim hiyerarşisi, eşanlamlılar, hastalık profilleri, negatif küme, frekans, IC ve hastalık grubu üretir.
- **Kullanıcının temel eylemi:** Yok (U3–U6 bunu kullanır).
- **Neden önemli:** Bütün eşleştirme ve açıklama bu yapıya dayanır.
- **Ayar düğmeleri:** Frekans çözücü tablosu. Çözülemeyen frekans için yedek ağırlık (0,5).
- **Başlangıç hedefi:** N ≈ 8.465 OMIM hastalığı. Yaklaşık 26.268 eşanlamlı. `HP:0001250` atalarında `HP:0000707` var.
- **Mini örnek:** "Seizure" → atalar → "Abnormality of the nervous system".
- **Kaçınılacaklar:** `NOT` satırlarını pozitif saymak. alt_id ve obsolete terimleri çözmemek.
- **Bağımlılıklar:** U1.

### U3 · Terim arama (R1)
- **Amaç ve kural:** Yazılan İngilizce ifade için en çok 10 HPO terimi önerir. Eşanlamlı eşleşmesinde eşleşen metni gösterir.
- **Kullanıcının temel eylemi:** Bulgu yazar, öneriden terim seçer.
- **Neden önemli:** Kullanıcı HPO bilmez. Yanlış eşleme klinik anlamı değiştirir.
- **Ayar düğmeleri:** Puan sırası: tam eşleşme > önek > bütün token'lar > örtüşme oranı. `k` değeri.
- **Başlangıç hedefi:** R1 ≥ %85 (ilk 3'te). p95 < 50 ms.
- **Mini örnek:** "fits since infancy" → `HP:0001250 Seizure` ilk 3'te.
- **Kaçınılacaklar:** Obsolete terim önermek. Gold sete özel kural yazmak.
- **Bağımlılıklar:** U2.

### U4 · Hasta profili ve sıralama (R3, R4, R9)
- **Amaç ve kural:** Üç durumlu profilden C2 ile bütün OMIM hastalıklarını sıralar ve en çok 5 aday döndürür. Gözlenen terim 2'den azsa çekimser kalır.
- **Kullanıcının temel eylemi:** Terim durumunu seçer, sıralamayı görür.
- **Neden önemli:** Ürünün kritik işlevi budur.
- **Ayar düğmeleri:** `use_frequency`, `freq_floor`, `absent_penalty` {0, 0,25, 0,5, 1,0}, `normalize` {none, disease_ic}. `disease_ic`: skor / √(hastalığın yayılımlı terimlerinin toplam IC'si) (Revizyon 4).
- **Beraberlik bilgisi (Revizyon 4):** `rank()` her aday için aynı skoru paylaşan hastalık sayısını (`tied_with`) ve gerekirse bir uyarı metni (`tie_note`) döndürür. Sıralamayı ve metrikleri değiştirmez.
- **Başlangıç hedefi:** Ödev 2'yi ±2 puanla yeniden üretmek. Sinir sistemi disjoint test Top-5 ≥ %20 (hedef; Ödev 2'de %16). p95 < 300 ms.
- **Mini örnek:** {seizure, global developmental delay, microcephaly} → 5 aday.
- **Kaçınılacaklar:** Teste göre ayar yapmak. Skoru dışarı göstermek.
- **Bağımlılıklar:** U2.

### U5 · Açıklama (R5)
- **Amaç ve kural:** Her aday için eşleşen, çelişen ve kaydedilmemiş bulgu listelerini üretir.
- **Kullanıcının temel eylemi:** Aday ayrıntısını açar, kanıtı kontrol eder.
- **Neden önemli:** Otomasyon yanlılığına karşı en önemli önlemdir. FDA CDS şeffaflık ilkesini karşılar.
- **Ayar düğmeleri:** Kaydedilmemiş listesinin uzunluğu (10). Eşleşme türleri (exact / broader).
- **Başlangıç hedefi:** Gösterilen adayların %100'ünde üç liste var.
- **Mini örnek:** "Matched: Seizure (exact); Conflicting: Microcephaly (patient absent); Not recorded: Hypotonia".
- **Kaçınılacaklar:** Unknown'u çelişen saymak.
- **Bağımlılıklar:** U2, U4.

### U6 · Gen paneli (R7)
- **Amaç ve kural:** Adayın genlerini kaynak ve sürümle gösterir. Test önermez.
- **Kullanıcının temel eylemi:** Referans olarak okur.
- **Neden önemli:** Gen listesinin test istemi sanılması bir tehlikedir (Ödev 2).
- **Ayar düğmeleri:** Yok.
- **Başlangıç hedefi:** Kaynaksız öneri 0. Gen anotasyonu olan adayların %100'ünde liste var.
- **Mini örnek:** "Genes (reference information only): SCN1A — HPO genes_to_disease.txt, 2026-09-01".
- **Kaçınılacaklar:** Varyantı neden gibi sunmak.
- **Bağımlılıklar:** U1.

### U7 · Girdi ekranı (R2)
- **Amaç ve kural:** Arama, terim listesi, 3 durumlu seçim, kaldırma, yaş/cinsiyet ve kırmızı bayrak listesi.
- **Kullanıcının temel eylemi:** Bulguları girer ve düzenler.
- **Neden önemli:** Kısa muayene süresinde veri girişinin yükünü belirler.
- **Ayar düğmeleri:** Öneri sayısı. Kırmızı bayrak maddeleri.
- **Başlangıç hedefi:** R2 %100. Uygulama `streamlit run` ile hatasız açılır.
- **Revizyon 5 eklemeleri:** iki sütunlu düzen (solda giriş, sağda canlı sonuç); ekledikten sonra arama kutusu temizlenir; 44 sık bulgu Türkçe veya İngilizce adla aranır/seçilir (`ardds.common_findings`, yalnız giriş yardımı; arama motoru U3 ve sıralama değişmez, R1 ölçümüne girmez); tek tıkla örnek vaka (dev bölmesi); durumlar yatay düğmeler.
- **Revizyon 6 eklemeleri (Begüm'ün tasarımı):** numaralı üç panel (1 Klinik bulgu ekle, 2 Hastanın bulguları, 3 Aday hastalıklar); yaş, cinsiyet, örnek vaka ve kırmızı bayraklar kenar çubuğunda; aday kartı kapalıyken de "Sıralama gerekçesi", eşleşen/çelişen/kaydedilmemiş sayıları ve kısa önizleme görünür, tam kanıt ve gen paneli kartın içindedir; yerel CSS teması (`app/styles.css`). İsteğe bağlı asistan açıksa üçüncü sütun olarak görünür (ayrıntı §4).
- **Mini örnek:** "fits" yaz → Seizure seç → present → kaldır.
- **Kaçınılacaklar:** Girilmemiş terimi absent göstermek. Engelleyici açılır pencere.
- **Bağımlılıklar:** U3, U4.

### U8 · Sonuç ekranı ve yeniden sıralama (R4, R6, R8)
- **Amaç ve kural:** En çok 5 aday, varsayılan kapalı ayrıntılar, uyarılar, sürüm bilgisi, sıra değişim işaretleri.
- **Kullanıcının temel eylemi:** Listeyi okur, bulgu ekleyip listenin değişimini izler.
- **Neden önemli:** Alarm yorgunluğu ve otomasyon yanlılığı riskini azaltır.
- **Ayar düğmeleri:** Aday sayısı (en çok 5). Ayrıntı açık/kapalı.
- **Başlangıç hedefi:** R4, R8 %100. R6 p95 < 2 s.
- **Mini örnek:** 1 terim → "Insufficient phenotype evidence". 3 terim → 5 aday.
- **Beraberlik uyarısı (Revizyon 4):** Gösterilen adaylar başka hastalıklarla aynı skoru paylaşıyorsa sonuçların üstünde sade bir uyarı ve her aday başlığında "shared level with N diseases" etiketi gösterilir.
- **Kaçınılacaklar:** `%` işareti, "probability" kelimesi, pop-up uyarı.
- **Bağımlılıklar:** U4–U7.

### U9 · Değerlendirme harness'i (yalnız geliştirme)
- **Amaç ve kural:** Phenopacket vakalarını etiketsiz profile çevirir. Sızıntı bayrağı ve PMID bölmesi uygular. U4'ün **aynı** fonksiyonunu çağırır.
- **Kullanıcının temel eylemi:** Yok. Geliştirici `scripts/run_eval.py` çalıştırır.
- **Neden önemli:** Dürüst doğrulama. Sızıntı Ödev 2'de sonucu %24,6'dan %80,1'e şişirdi.
- **Ayar düğmeleri:** `--split`, `--method`, `--subset`, seed.
- **Başlangıç hedefi:** 10.345 değerlendirilebilir vaka, 2.626 disjoint, 960 sinir sistemi disjoint (Ödev 2; fark açıklanır).
- **Mini örnek:** `run_eval.py --split dev --method c2 --subset neuro_disjoint`.
- **Güven aralığı (Revizyon 4):** %95 Wilson aralığı (Ödev 2 normal yaklaşım kullanmıştı; Wilson küçük n'de daha doğrudur). Kümelenme etkisi `scripts/r3_robustness.py` ile yalnız dev bölmesinde PMID bootstrap'ıyla gösterilir.
- **Kaçınılacaklar:** Test bölmesini birden çok kez skorlamak. Etiketi profile koymak.
- **Bağımlılıklar:** U2, U4.

**Yol haritası ve sayı hesabı**

| Milestone | Birimler |
|---|---|
| M1 | U1–U6 (U1'in indirme kısmı M0'da) |
| M2 | U9 |
| M3 | U7–U8 |
| M4 | U3 ve U5'in doğrulaması |

- Toplam: 9 birim, 9 gereksinim (8 Must, 1 Should), 7 milestone (M0–M6), 46 kart.
- Gereksinim kapsaması: her R en az bir birimde ve `reports/verification.md` içinde bir satırda.

## 4. Teknik mimari, güvenlik ve gizlilik

**Katmanlar**
- Donanım yok, gömülü yazılım yok.
- **İstemci:** tarayıcı.
- **Sunucu:** aynı bilgisayarda Streamlit (`localhost:8501`).
- **Uygulama mantığı:** Python paketi `ardds`.
- **Veri:** yerel dosyalar.
- **İstemci-sunucu sınırı:** Bütün hesaplama sunucu tarafında, aynı makinede yapılır. Dış ağa yalnız `M0-02` veri indirmesi sırasında çıkılır. Uygulama çalışırken dışarıya istek gönderilmez. **Tek istisna (Revizyon 6):** isteğe bağlı açıklama asistanı `ARDDS_AI_ENABLED=1` ve bir API anahtarıyla açıldığında, kullanıcı bir soru sorduğunda veya "Uyarıları AI ile açıkla" düğmesine bastığında seçilen LLM sağlayıcısına (varsayılan Anthropic) istek gider. Varsayılan ayarda asistan kapalıdır ve bu istisna oluşmaz.
- **Açıklama asistanı (Revizyon 6, isteğe bağlı):** `src/ardds/assistant/` ve `app/assistant_panel.py`. Sıralama motorunu çağırmaz ve değiştirmez; ekrandaki `rank()`/`explain()` çıktısının dondurulmuş kopyasını okur. Kural tabanlı klinik uyarılar modelsiz çalışır. Tanı, test ve tedavi soruları modele gönderilmeden yerelde reddedilir; getirilmemiş atıf ve tanımlayıcılar silinir; yüzde veya olasılık ifadesi içeren yanıt gösterilmez (kural 5). Kabul ölçütlerine (R1–R9) ve değerlendirme sonuçlarına girmez; gerçek bir modelle doğrulanmamıştır.

**Klasör yapısı (`/Users/bugra/Desktop/interdisciplinary/ARDDS`)**
```
src/ardds/      paket kodu (U1–U6, U9)
tests/          pytest testleri
app/            streamlit_app.py (U7–U8)
scripts/        setup_data, run_eval, ablation, test_run, time_rerank, eval_r1, make_figures, build_report, build_slides, check_numbers
config/         ranker.json, ranker.sha256 (M2-04'te yazılır)
data/           indirilen veri, VERSIONS.json, split.json, cache/
reports/        sayısal sonuçlar (json/md), final/ (rapor, sunum, şekiller)
evidence/       screens/ (ekran görüntüleri)
docs/           A1.txt, A2.txt (ödev metinleri), protokoller, kontrol listeleri
deliverables/   teslim paketi
```

**Komutlar** (`ARDDS/` içinden)
```
Kurulum      : python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/pip install -e .
Veri         : .venv/bin/python scripts/setup_data.py
Test         : .venv/bin/python -m pytest -q
Uygulama     : .venv/bin/streamlit run app/streamlit_app.py
Değerlendirme: .venv/bin/python scripts/run_eval.py --split dev --method c2 --subset neuro_disjoint --out reports/X.json
```
Bağımlılıklar `requirements.txt` dosyasında sabit sürümlüdür: pandas, numpy, streamlit, pytest, matplotlib, python-docx, python-pptx, docx2pdf. Yeni bağımlılık ekleme veya sürüm yükseltme Buğra'nın onayıyla yapılır.

**Veri biçimi ve sürümleme**
- `data/VERSIONS.json`: her dosya için URL, indirme zamanı, SHA-256, dosya içindeki sürüm satırı.
- `config/ranker.json`: ayar. `config/ranker.sha256`: `M2-04` onayında yazılır. `scripts/run_eval.py --split test` iki durumda çalışmayı reddeder: hash eşleşmiyorsa veya `reports/test_final.json` zaten varsa.
- `reports/*.json`: her dosyada `generated_at`, `config_sha256` ve `data_versions` alanları bulunur.
- Paket sürümü `ardds.__version__` olarak tutulur ve her milestone'da artar: M1 → 0.1, M2 → 0.2, … M5 → 1.0.

**Modül arayüzleri** (değişmesi plan değişikliğidir)
```
ontology.py    load_ontology(path) -> Ontology
               .terms[id] -> {name, synonyms:list, parents:list, obsolete:bool, definition:str|None}
               .canon(id) ; .ancestors(id) -> set (kendisi dahil) ; .top_level(id) -> set
annotations.py load_hpoa(path, onto) -> Annotations
               .profiles[dis] -> {term: {"freq": float, "onset": str|None}} ; .negated[dis] -> set
               .names[dis] ; .refs[dis] -> set("PMID:x") (tüm aspect'ler) ; .ic[term] ; .N ; .group(dis)
search.py      search_terms(onto, query, k=10) -> [{id, name, matched_text, kind:"label"|"synonym"}]
profile.py     Profile(observed, excluded, unknown, age=None, sex=None)
               .set_status(term, "present"|"absent"|"unknown") ; .remove(term) ; to_dict / from_dict
rank.py        load_config(path) ; rank(profile, ann, onto, cfg, k=5) ->
                 {"abstain": bool, "message": str|None, "candidates": [{"disease_id","name","rank","score"}]}
               rank_all(profile, ann, onto, cfg) -> [(dis, score)] ; rank_c1(profile, ann, onto) -> [(dis, score)]
explain.py     explain(profile, dis, ann, onto) -> {"matched":[{"patient","disease","match"}],
                 "conflicting":[{"term","reason":"patient_absent"|"disease_negated"}], "not_recorded":[{"term","freq"}]}
genes.py       load_genes(path, versions_path) -> Genes ; .for_disease(dis) ->
                 {"genes":[{"symbol","source","version"}], "test_note":"no verified test recommendation"}
evalset.py     load_cases(dir, onto, ann) -> [Case(id, pmid, observed, excluded, disease, group, leak)]
               make_split(cases, seed=42, test_frac=0.3) ; case.to_profile() -> Profile (etiketsiz)
eval_metrics.py evaluate(cases, ranker_fn) -> {"n","top1","top3","top5","mrr","ci95_top5","latency_ms"}
```
`score` yalnız iç kullanım içindir.

**Güvenlik ve gizlilik**
- Gerçek hasta verisi kullanılmaz. Phenopacket Store yayımlanmış ve kimliksizleştirilmiş vakalardır; insan deneği içermez.
- Uygulama oturum verisini yalnız bellekte (`st.session_state`) tutar. Diske, log'a veya ağa hasta bilgisi yazmaz. Log'lara yalnız süre ve sayılar yazılır. Asistan açıksa sağlayıcıya yalnız HPO/OMIM kimlikleri, terim adları, motor çıktısı ve hekimin sorusu gider; yaş ve cinsiyet gönderilmez. Kimlik numarası veya e-posta içeren soru gönderilmez. Yerel ayar Google Gemini'nin ücretsiz katmanını kullanır (`gemini-3.5-flash-lite`, OpenAI uyumlu adres; Buğra'nın kararı, 2026-12-13); ücretsiz katmanda gönderilen içerik sağlayıcının ürün geliştirmesinde kullanılabilir, bu yüzden gerçek hasta verisi asla girilmez.
- Varsayılan kurulumda sır yoktur. Asistan için API anahtarı yalnız ortam değişkeninden veya projede izlenmeyen yerel `.env` dosyasından okunur; `.env.example` boş şablondur. Anahtar sohbete, belgeye veya teslim paketine yazılmaz; `.env` teslim paketine girmez.
- Regülasyon: ürün bir ders prototipidir, piyasaya sürülmez. Klinik kullanımda EU MDR Rule 11 kapsamında tıbbi cihaz sayılacağı, gerçek veride KVKK uygulanacağı raporda belirtilir.
- "Research use only" etiketi her ekranda bulunur (§2 kural 6).

## 5. Milestone'lar

Her milestone `Mx-00` onayıyla açılır ve kapanış raporu kartıyla biter. Kartlar `WORKBOARD.md` içindedir.

**Kaba süre tahmini (toplam 2 gün):**

| Milestone | Tahmini süre |
|---|---|
| M0 | 1 saat |
| M1 | 4 saat |
| M2 | 3 saat |
| M3 | 3 saat |
| M4 | 3 saat |
| M5 | 5 saat |
| M6 | Teslim sonrası, savunma tarihine göre |

Gün 1 (Cumartesi 2026-12-12): M0–M2. Gün 2 (Pazar 2026-12-13): M3–M5. **Teslim: Pazar 2026-12-13, 20.00.** Her raporda gerçek süreyle yeniden hesaplanır.

**Sıra:** M0 → M1 → M2 → M3 → M4 (MVP) → M5 (teslim) → M6.

**Gecikme olursa kesilecek sıra:**
1. M5 sunumu kısalt.
2. M5 şekil sayısını azalt.
3. M4 uzman incelemesini kısalt.

M0–M4 ve final rapor kesilmez.

### M0: Kurulum
- **İş:**
  - Planı ve teslim tarihini onaylat (G0).
  - Klasör yapısı, sanal ortam, bağımlılıklar.
  - Veriyi indir ve sürümle.
- **Bitti:**
  - `pytest -q` smoke testi geçer, `import ardds` çalışır.
  - 3 veri dosyasının hash'i `data/VERSIONS.json` ile eşleşir (G1).

### M1: Motor
- **İş:** U1–U6: ontoloji, anotasyon/IC/frekans/grup, terim arama, profil, C1/C2 sıralama, açıklama, gen paneli.
- **Bitti:**
  - Bütün testler geçer.
  - Arama p95 < 50 ms, `rank` p95 < 300 ms.
  - Çekimser kalma, determinizm ve etiket yalıtımı testleri geçer.
  - Kaynaksız gen önerisi 0 (G2).

### M2: Değerlendirme
- **İş:** U9; Ödev 2 yeniden üretimi; dev ablasyonu; ayar dondurma onayı; kilitli test koşusu.
- **Bitti:**
  - `reports/a2_reproduction.json` ±2 puan.
  - `reports/ablation_dev.md` var.
  - `config/ranker.sha256` var.
  - `reports/test_final.md` R3 kararını içerir (G3).

### M3: Uygulama
- **İş:** U7–U8; yeniden sıralama; gecikme ölçümü; ekran görüntüleri.
- **Bitti:**
  - AppTest'ler (R2, R4, R8, sıra işareti) geçer.
  - `streamlit run` hatasız açılır.
  - `reports/latency.json` p95 < 2 s.
  - `evidence/screens/` altında 3 ekran görüntüsü.

### M4: Doğrulama (MVP)
- **İş:** R1 ifade seti ve ölçümü; UI kontrol listesi; uzman incelemesi; R1 bağımsız gözden geçirme; kullanılabilirlik protokolü; R1–R9 matrisi; README ve temiz kurulum.
- **Bitti:**
  - `reports/verification.md` 9 satır.
  - Bütün testler geçer.
  - Temiz kopyada kurulum ve uygulama çalışır (G4).

### M5: Final raporu ve teslim
- **İş:** şekiller; rapor bölümleri; taslak ve yazar onayı; Word ve PDF; sunum, savunma soruları, demo akışı; sayı kontrolü; teslim paketi.
- **Bitti:**
  - `deliverables/` içinde PDF, docx, pptx, kaynak zip ve README var.
  - `check_numbers.py` eşleşmeyen sayı 0.
  - Yer tutucu 0.
  - Testler geçer (G5).

### M6: Teslim sonrası (savunma ve kapanış)
- **İş:** Teslimden sonra demo provası, savunma sonrası geri bildirim kaydı ve gerekirse küçük düzeltmeler.
- **Bitti:**
  - Demo akışı temiz kurulumda baştan sona çalıştı (ekran görüntüsü).
  - Geri bildirim `docs/feedback.md` dosyasında.

## 6. Milestone geri bildirim raporu

Her milestone sonunda bu 10 başlıkla, Türkçe ve kısa yaz. Gerçekleri süsleme.

1. **Durum:** hangi milestone; bitti mi (evet / kısmen / hayır).
2. **Bitti ölçütleri:** her madde için geçti / kaldı / doğrulanamadı ve kanıtı (dosya yolu, test sonucu, ekran görüntüsü). Kalite kapısının durumu.
3. **Yapılanlar:** en fazla 10 madde.
4. **Doğrulanamayanlar ve geçici çözümler:** atlanan test, bilinen hata, varsayım.
5. **Plandan sapmalar:** ne değişti, neden.
6. **Emek:** tahmini ve gerçek süre; kalan takvimin yeniden hesabı.
7. **Riskler:** en büyük 3 risk ve her birinin önlemi.
8. **Karar bekleyenler:** seçenekler ve öneri.
9. **Sahibinden beklenen elle adımlar:** onaylar, ekran görüntüsü, Word'de PDF vb.
10. **Sonraki milestone planı:** ilk 3 kart ve gerçekten gerekli sorular.

Rapor şu cümleyle biter: "Onay gelmeden bir sonraki milestone'a geçmeyeceğim."

## 7. Sahibinin işleri, riskler ve açık sorular

**Buğra'nın işleri:**
- Her `Mx-00` başlangıç onayı. `M2-04` ayar dondurma onayı. `M5-05` taslak ve yazar onayı.
- Gerekirse ekran görüntüleri (ajanın tarayıcı aracı yoksa).
- Gerekirse Word'de "Save as PDF".
- Teslim kararı ve dersin sistemine yükleme. Savunma ve sunum.

**Riskler**

| ID | Risk | Önlem |
|---|---|---|
| RK1 | Sızıntı sonuçları şişirir | Birincil sonuç disjoint test bölmesi |
| RK2 | R3 hedefi tutmaz (Ödev 2'de sinir sistemi disjoint %16, hedef %20) | Dev ablasyonu; tutmazsa dürüst raporlama, C1'e fark ve bütün set sonuçları. **Gerçekleşti (Revizyon 4):** R3 FAIL, `reports/r3_robustness.md` |
| RK3 | HPOA frekans alanı karışık biçimde | Tablo testleri, yedek ağırlık ve sayaç |
| RK4 | Hastalık grubu sezgiseli çok sistemli hastalıkları yanlış atar | Sınırlılık olarak raporlanır |
| RK5 | Test önerisi için güvenilir kaynak yok | R7: yalnız kaynaklı gen bilgisi |
| RK6 | Katılımcılı kullanılabilirlik testi yok | Uzman incelemesi + protokol; sınırlılık |
| RK7 | R1 seti klinisyen doğrulamasız | Ajanlar arası bağımsız gözden geçirme; sınırlılık |
| RK8 | Kapsam kayması (NLP, Türkçe, laboratuvar) | Çıkış dışı listesi (§3) |
| RK9 | 2 günlük süre yetmez | Kesme sırası (§5); MVP noktası M4 |
| RK10 | Kullanıcı ilk adayı tanı sanar | Kural 5 ve 6; çelişen kanıt gösterimi (U5) |
| RK11 | Sürüm kontrolü ve yedek olmadığından hatalı değişiklik geri alınamaz | Silme, baştan yazma ve toplu değişiklikten önce onay (§1); `WORKLOG.md` değişen dosya listeleri; kartlar küçük tutulur. Yedeksiz çalışmayı Buğra bilerek seçti (2026-12-12) |
| RK12 | Bilgisayar arızası veya dosya kaybında her şey kaybolabilir | Proje yedeği alınmaz (Buğra kararı). Kalan önlem: `M5-08` teslim paketini (`deliverables/`) oluşturur; Buğra teslimi ders sistemine yükler. Time Machine açıksa macOS yedeği kendiliğinden devam eder |
| RK13 | Ajanlar arası devirde bilgi kaybı | `HANDOFF.md`, kart notları, `WORKLOG.md` kaydı; bir oturumda bir kart |
| RK14 | Açıklama asistanı yanlış veya kaynaksız metin üretir; hekim LLM metnini kanıt sanar | Varsayılanda kapalı; motoru değiştiremez; kaynak numarası zorunlu, getirilmemiş atıf silinir; tanı/test/tedavi soruları yerelde reddedilir; yüzde/olasılık yanıtı engellenir; panelde "AI metni hatalı olabilir" uyarısı. Gerçek modelle değerlendirilmedi; raporda sınırlılık olarak yazılır (Revizyon 6) |

**Açık sorular**

| ID | Soru | Ne zaman kararlaşır |
|---|---|---|
| Q1 | ~~Yedek yöntemi~~ Yanıtlandı: yedek alınmaz (Buğra, 2026-12-12) | M0-00 |
| Q2 | ~~Kesin teslim tarihi~~ Yanıtlandı: Pazar 2026-12-13, 20.00 | M0-00 |
| Q3 | Savunma/sunum tarihi ve süresi (sunum uzunluğunu belirler) | M5-00 |
| Q4 | R3 tutmazsa raporun çerçevesi | M2 kapanış raporu |
| Q5 | Final rapor yazar bilgisi | M5-05 |
| Q6 | Dersin final raporu için şablonu var mı? Klasörde yok; varsa M5 ona uyar | M5-00 |

## 8. Değişiklik kaydı

En yeni üstte. Geliştirme ajanı bu bölümü ve `HANDOFF.md`'yi okumadan işe başlamaz.

### Revizyon 6 · 2026-12-13 · Buğra'nın kararı, Claude işledi
- **Ne değişti:**
  - Ekip arkadaşı Begüm Sude Bölükbaş'ın kendi kopyasında yaptığı değişiklikler Buğra'nın onayıyla projeye alındı (`WORKLOG.md` → EXT-BEGUM). Arayüz yeniden tasarlandı (U7–U8; §3A'daki Revizyon 6 eklemeleri).
  - İsteğe bağlı açıklama asistanı eklendi (§4). Varsayılanda kapalıdır; kapalıyken uygulama Revizyon 5 ile aynı ağ ve gizlilik davranışındadır. §3'teki "serbest metin NLP/LLM çıkış dışı" kuralının sınırlı istisnasıdır: bulgu girişi ve sıralama LLM kullanmaz.
  - Ödev 2'nin seçtiği C2 konsepti değişmedi. Asistan, C3'teki LLM'den farklı olarak sıralama yapmaz, yalnız mevcut sonucu açıklar. Ödev 2 BOM'undaki "LLM / NLP API: 0 TL" satırı varsayılan kurulum için geçerlidir; asistan açılırsa API ücreti doğar ve açmadan önce Buğra'ya aylık maliyet sorulur.
  - Yeni risk RK14. Test sayısı 102 (65 + 37 asistan testi). Rapor (`s1_4.md`, `s5_6.md`, `s7_11.md`), `reports/verification.md`, kullanım kılavuzu ve terimler sözlüğü güncellendi.
  - Begüm'ün kopyasındaki `.gitignore` dosyası, anahtarların paylaşılmasını önlemek için korundu. Bu klasörde sürüm kontrolü kullanılmaz (§1 değişmedi).
- **Neden:** Buğra'nın kararları: "Evet, aktar" ve "Evet, Revizyon 6".
- **Etkilenen kartlar:** `M5-05` (Bölüm 9'a Begüm'ün katkısı yazılmalı), `M5-06` (Şekil 2–4 Begüm'ün arayüzüyle yeniden çekilmeli; asistan kapalıyken), `M5-07` (savunmada "LLM var mı?" sorusu: sıralama LLM'siz, asistan isteğe bağlı ve kapalı), `M5-08` (`.env` teslim paketine girmez).
- **Onay:** Buğra, 2026-12-13.

### Revizyon 5 · 2026-12-12 · Buğra'nın kararı, Claude işledi
- **Ne değişti:**
  - Arayüz sadeleştirildi: iki sütunlu düzen, "Nasıl kullanılır (3 adım)" kutusu, kenar çubuğunda "Örnek vakayı yükle", ekledikten sonra arama kutusunun temizlenmesi, yaş/cinsiyetin kapalı kutuya alınması, yatay durum düğmeleri (✅ ❌ ❓), aday kartında özet satırı ve sade dilde eşleşme/çelişki açıklamaları, "Etiketler ne anlama geliyor?" açıklaması.
  - 44 sık klinik bulgu için Türkçe/İngilizce giriş yardımı (`src/ardds/common_findings.py`). §2'deki "Türkçe girdi kapsam dışı" kuralının sınırlı bir istisnasıdır: serbest Türkçe arama yoktur, yalnız sabit listedeki bulgular tanınır. Arama motoru (U3), sıralama (U4) ve R1 ölçümü değişmez.
  - Kullanım kılavuzu (`quickstart/ARAYUZ_KULLANIM_KILAVUZU.md`) yeni arayüze göre yazıldı; yeni `quickstart/TERIMLER_SOZLUGU.md` (ekran ifadeleri, teknik ve değerlendirme terimleri, 44 sık bulgu).
  - Rapor (`s1_4.md`, `s5_6.md`, `s7_11.md`) ve `reports/verification.md` güncellendi; test sayısı 65.
- **Neden:** Buğra'nın isteği: "arayüzü daha iyi ve kolay bir hale getirir misin", kılavuzun güncellenmesi ve terimler için ayrı bir dosya.
- **Etkilenen kartlar:** `M5-06` (rapordaki Şekil 2–4 ekran görüntüleri yeni arayüzle yeniden çekilmeli), `M5-07` (demo akışı kılavuzun 2. ve 7. bölümünü kullanabilir).
- **Onay:** Buğra'nın 2026-12-12 isteği.

### Revizyon 4 · 2026-12-12 · Buğra'nın kararı, Claude işledi
- **Ne değişti:**
  - **Beraberlik açıklığı:** Genel profillerde yüzlerce hastalık aynı C2 skorunu alıyor ({seizure, microcephaly} için 817). Ekrandaki 5 aday bunların OMIM numarası en küçük olanlarıydı. `rank()` artık `tied_with` ve `tie_note` döndürür; arayüz uyarı ve aday etiketi gösterir (U4, U8).
  - **`disease_ic` formülü tanımlandı:** Plan formülü vermemişti. İlk uygulama toplam IC'ye bölüyordu (dev Top-5 %0,00–%0,23). Karekök normalizasyonu olarak tanımlandı; dev ablasyonu yeniden koşuldu (en iyi `disease_ic` satırı %7,85). Seçilen ayar A01 ve `config/ranker.sha256` değişmedi. `scripts/ablation.py` artık dondurulmuş config'in üstüne yazmaz.
  - **R3 kararı PARTIAL → FAIL:** Kilitli testte C2 ve C1 GA'ları örtüşüyor (R3'ün ikinci koşulu tutmuyor). Test alt kümesi küçük ve kümeli (101 vaka, 39 PMID, 24 hastalık). Aynı yöntem dev'de %14,75, tüm veride %16,23. Test bölmesi yeniden skorlanmadı; analiz `scripts/r3_robustness.py` → `reports/r3_robustness.md`.
  - **Güven aralığı:** Wilson aralığı plana yazıldı (U9).
  - **Rapor ve doğrulama:** `reports/final/s1_4.md`, `s5_6.md`, `s7_11.md`, `reports/verification.md`, `reports/ablation_dev.*`, `reports/final/fig/ablation.png` güncellendi. Test sayısı 60.
- **Kayda alınan plan dışı eklemeler (Antigravity, WORKLOG'da yoktu):** arayüzde TR/EN dil düğmesi (varsayılan İngilizce; §1 arayüzün İngilizce olmasını söyler), `quickstart/` klasörü, `PROJE_ONERILERI.md`. Dosyalar silinmedi; silme kararı Buğra'nındır.
- **Neden:** Teslim öncesi inceleme (Claude) bu sorunları buldu.
- **Etkilenen kartlar:** `M5-05` notu (Buğra'ya Revizyon 4 değişiklikleri de sunulur), `M5-08` notu (sayı kontrolü `reports/r3_robustness.json` dosyasını da kapsar). Tamamlanmış kartların kanıtları tarihsel kayıt olarak bırakıldı.
- **Onay:** Buğra, 2026-12-12: "Hepsini düzelt".

### Revizyon 3 · 2026-12-12 · Buğra'nın kararı, Claude işledi
- **Ne değişti:**
  - Milestone yedekleri kaldırıldı; çalışma doğrudan proje klasöründe yapılır.
  - Teslim tarihi belirlendi: Pazar 2026-12-13, 20.00.
  - M0-00 onaylandı.
- **Neden:** Buğra'nın M0-00 cevapları: "yedek yok direk dosya üzerinde çalışıcaz", "pazar 20.00", "Onaylıyorum".
- **Sapma:** Sistem promptu her milestone'da tarihli yedek istiyor. Buğra yedeksiz çalışmayı seçti. Risk RK11–RK12'de, Buğra'nın kabulüyle.
- **Etkilenen kartlar:**
  - Eski `M0-03` (yedek scripti) kaldırıldı; eski `M0-04` artık `M0-03`.
  - Bütün kapanış kartlarından "yedeği al" çıkarıldı.
  - `M5-09` notu güncellendi.
  - `M0-00` Yapıldı.
- **Onay:** Buğra, 2026-12-12: "Onaylıyorum".

### Revizyon 2 · 2026-12-12 · Buğra'nın kararı, Claude işledi
- **Ne değişti:**
  - Belgeler Buğra'nın 5 belgelik sistem promptuna uyduruldu: §3 kalite kapıları G0–G5, §3A birim şartnamesi U1–U9, §4 güvenlik/gizlilik ve veri sürümleme, §6 10 başlıklı rapor, §7 riskler RK11–RK13 ve milestone'lu açık sorular.
  - Her milestone `Mx-00` onayıyla açılır ve kapanışta onay beklenir (Revizyon 1'deki K1–K3 düzeninin yerine).
  - Kalan iki onay kartı korundu: ayar dondurma `M2-04`, final taslak `M5-05`.
  - M6 eklendi. Panodaki kilit satırı ve "Dondurulmuş ayar" satırı kaldırıldı; ayar hash'i `config/ranker.sha256` dosyasına taşındı.
  - Sürüm kontrolüne dair bütün ifadeler belgelerden çıkarıldı.
- **Neden:** Buğra'nın sistem promptu; onay ve kilit satırı için Buğra'nın 2026-12-12 cevapları.
- **Sapma:** Prompt yalnız ilk iki milestone'un ayrıntılı kartlarla açılmasını istiyor. Buğra bütün milestone'ların kartlarının panoda ayrıntılı kalmasını seçti (2026-12-12).
- **Etkilenen kartlar:** Bütün milestone'lara `Mx-00` eklendi; M0 kartları yeniden sıralandı; `M2-04`, `M2-05` ve `M5-05`'in notları güncellendi; M6-00–M6-03 eklendi.
- **Onay:** Buğra, 2026-12-12: "Prompta uy", "Hepsi panoda kalsın", "Belgeler Türkçe", "Kilit satırını kaldır".

### Revizyon 1 · 2026-12-12 · Buğra'nın kararı, Claude işledi
- **Ne değişti:** Çalışma sistemi 03.20 şablonundan uyarlandı. Tek dosyalık eski görev listesi (T01–T27) M0–M5 kartlarına taşındı. Tek kişilik çalışma kararları alındı (R1 seti ajanlarca, uzman incelemesi, yazar bilgisi sonra).
- **Neden:** Proje tek kişiyle ve sırayla çalışan birden çok ajanla 2 günde bitecek.
- **Etkilenen kartlar:** Hepsi (ilk sürüm).
- **Onay:** Buğra, 2026-12-12: "Claude editör + herkes uygular", "ARDDS/ içinde, eskiyi değiştir".
