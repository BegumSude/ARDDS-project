# ARDDS · Terimler Sözlüğü

Bu dosya ARDDS ekranında, raporda ve sunumda geçen İngilizce ifadelerin ve teknik terimlerin Türkçe karşılıklarını toplar. Son bölüm, arayüzde Türkçe aranabilen **44 sık klinik bulgunun** listesidir.

İçindekiler:
1. Ekrandaki İngilizce ifadeler
2. Bulgu durumları ve kart etiketleri
3. Teknik terimler ve kısaltmalar
4. Değerlendirme (rapor ve sunum) terimleri
5. Sık klinik bulgular: Türkçe → İngilizce HPO terimi

---

## 1. Ekrandaki İngilizce ifadeler

| İngilizce (ekranda) | Türkçe karşılığı | Ne demek |
| --- | --- | --- |
| Not a diagnosis · Research use only | Tanı koymaz · Yalnız araştırma amaçlıdır | Kalıcı güvenlik uyarısı |
| Rare Disease Differential Support | Nadir hastalık ayırıcı tanı desteği | Uygulamanın amacı |
| Clinical decision support · Research prototype | Klinik karar destek · Araştırma prototipi | Başlık üstündeki etiket |
| Patient information | Hasta bilgileri | Kenar çubuğunda yaş ve cinsiyet; sıralamada kullanılmaz |
| Quick start · Load example case | Hızlı başlangıç · Örnek vakayı yükle | Hazır bir profil doldurur |
| Red-Flag Checklist | Kırmızı bayrak kontrol listesi | Nadir hastalık şüphesi uyandıran 6 madde; yalnız not |
| Add clinical findings | Klinik bulgu ekle | Bölüm 1 |
| Clinical finding | Klinik bulgu | Arama kutusu |
| Suggested HPO terms | Önerilen HPO terimleri | Aramaya uyan terimler |
| From the common findings list | Sık bulgular listesinden | Türkçe aramayla eşleşen sık bulgular |
| Other HPO suggestions | Diğer HPO önerileri | Türkçe aramada kapalı duran İngilizce öneriler |
| matched synonym | eşleşen eşanlamlı | Terim adıyla değil eşanlamlısıyla eşleşti |
| Pick from common findings | Sık bulgulardan seçin | "ya da" çizgisinin altındaki açılır sık bulgular listesi |
| Add / Added | Ekle / Eklendi | Profile ekle düğmesi |
| Age / Sex | Yaş / Cinsiyet | Yalnız bağlam bilgisi |
| Patient findings | Hastanın bulguları | Bölüm 2, profil |
| Clear profile | Profili temizle | Bütün bulguları siler |
| ✕ (Remove) | Kaldır | Bulguyu profilden çıkarır |
| Candidate diseases | Aday hastalıklar | Bölüm 3 |
| Insufficient phenotype evidence | Yetersiz fenotip kanıtı | 2'den az "var" bulgu; sıralama yapılmaz |
| A disease not listed is not excluded. | Listede olmayan bir hastalık dışlanmış sayılmaz. | Güvenlik notu |
| Up to N diseases share the same match level… | En çok N hastalık aynı eşleşme düzeyinde… | Aynı skor (beraberlik) uyarısı |
| shared level with N diseases | N hastalıkla aynı düzeyde | Kart başlığındaki beraberlik etiketi |
| N matched · N conflicting · N not recorded | N eşleşen · N çelişen · N kaydedilmemiş | Kart altındaki sayılar |
| Why this rank: | Sıralama gerekçesi: | Kartın neden bu sırada olduğunu anlatan kısa cümle |
| Expected, not recorded | Beklenen, kaydedilmemiş | Önizlemedeki kaydedilmemiş bulgular |
| +N more in full evidence | +N tane daha, tüm kanıtlarda | Kalan maddeler kart açılınca görünür |
| Matched findings | Eşleşen bulgular | Hastada olup hastalıkta da kayıtlı olanlar |
| Conflicting findings | Çelişen bulgular | Hasta ile hastalık kaydının uyuşmadığı bulgular |
| Annotated findings not recorded | Kaydedilmemiş hastalık bulguları | Hastalıkta kayıtlı ama profilde olmayan bulgular |
| reference freq | referans sıklık | Bulgunun hastalıkta görülme sıklığı (0–1) |
| Associated genes (reference information only) | İlişkili genler (yalnız referans bilgisi) | Gen bilgisi; test önerisi değildir |
| Test guidance: no verified test recommendation | Test rehberliği: doğrulanmış test önerisi yoktur | Sabit güvenlik notu |
| What do the labels mean? | Etiketler ne anlama geliyor? | Etiket açıklamaları |
| new / ↑N / ↓N | yeni / N sıra yükseldi / N sıra düştü | Sıra değişim işaretleri |
| Data provenance | Veri kaynağı | Alt bilgideki sürüm ve SHA-256 satırı |
| AI assistant / Hide assistant | AI asistan / Asistanı gizle | İsteğe bağlı asistan panelini açar/kapatır (yalnız asistan etkinse) |
| Clinical assistant · Connected / Not connected | Klinik asistan · Bağlı / Bağlı değil | Asistan paneli; model bağlı mı |
| Clinical alerts (rule-based) · Attention / Caution / Note | Klinik uyarılar (kural tabanlı) · Dikkat / Uyarı / Not | Modelsiz, sabit kurallarla üretilen uyarılar ve düzeyleri |
| Explain alerts with AI | Uyarıları AI ile açıkla | Uyarıları modele sade metin olarak yazdırır |
| Ask about this session · Suggested questions | Bu oturum hakkında sorun · Önerilen sorular | Asistan sohbeti |
| Sources (N) | Kaynaklar (N) | Asistan yanıtının dayandığı numaralı kaynaklar |
| ARDDS safety rule | ARDDS güvenlik kuralı | Tanı/test/tedavi sorusu modele gönderilmeden reddedildi |
| Clear conversation | Sohbeti temizle | Asistan sohbetini siler |

## 2. Bulgu durumları ve kart etiketleri

| İfade | Türkçe | Açıklama |
| --- | --- | --- |
| present (Present / Var) | var, mevcut | Hastada gözlendi. Sıralamada kullanılır |
| absent (Absent / Yok) | yok | Bakıldı, bulunmadı. Bu bulguya sahip adaylarda çelişki olarak görünür |
| unknown (Unknown / Bilinmiyor) | bilinmiyor | Bakılmadı veya emin değil. Asla çelişki sayılmaz |
| exact match (`exact`, etiket: exact / birebir) | birebir eşleşme | Hastanın terimi hastalık terimiyle aynı |
| related term (`broader`, etiket: related / ilişkili) | ilişkili terim | Terimler HPO hiyerarşisinde üst/alt ilişkili |
| `patient_absent` | hastada yok | Hasta için "yok" işaretlendi ama hastalıkta genellikle bulunur |
| `disease_negated` | hastalıkta dışlanmış | Hastada var ama hastalık kaydında bu bulgunun olmadığı yazıyor |
| tie / shared level | beraberlik / aynı düzey | Birden çok hastalığın skoru tam olarak aynı |
| abstain | çekimser kalma | Yetersiz bulguda sıralama yapmama kuralı |

## 3. Teknik terimler ve kısaltmalar

| Terim | Türkçe | Açıklama |
| --- | --- | --- |
| HPO (Human Phenotype Ontology) | İnsan Fenotip Ontolojisi | Klinik bulguların standart, hiyerarşik sözlüğü |
| HPO term, `HP:0001250` | HPO terimi | Tek bir bulgunun kimliği (ör. HP:0001250 = Seizure) |
| synonym | eşanlamlı | Aynı terimin başka yazılışı |
| ancestor / descendant | üst terim (ata) / alt terim (torun) | Hiyerarşide daha genel / daha özel terim |
| ontology | ontoloji | Kavramların ve aralarındaki ilişkilerin yapılandırılmış listesi |
| phenotype | fenotip | Hastanın gözlenen klinik özellikleri |
| phenotype profile | fenotip profili | Hastanın var/yok/bilinmiyor bulgu listesi |
| OMIM, `OMIM:230650` | Online Mendelian Inheritance in Man | Genetik hastalık kataloğu ve hastalık kimliği |
| annotation (HPOA, `phenotype.hpoa`) | anotasyon | Bir hastalıkta hangi bulguların görüldüğü kaydı |
| frequency | sıklık | Bulgunun hastalıkta görülme oranı |
| IC (Information Content) | bilgi içeriği | Bulgunun ne kadar özgül olduğu: nadir bulgu = yüksek IC. IC = −ln(n/N) |
| knowledge-based AI | bilgi tabanlı yapay zekâ | Uzmanların hazırladığı bilgiyle (burada HPO ontolojisi ve anotasyonlar) çıkarım yapan yapay zekâ; ARDDS'nin sıralaması böyledir |
| LLM (large language model) | büyük dil modeli | Metin üreten yapay zekâ modeli. ARDDS'de yalnız isteğe bağlı, varsayılanda kapalı asistanda kullanılır; sıralamada kullanılmaz |
| API key | API anahtarı | LLM sağlayıcısına bağlanmak için gizli anahtar; yalnız yerel `.env` dosyasında durur, paylaşılmaz |
| `.env` / `.env.example` | yerel ayar dosyası / boş şablonu | Asistan ayarları ve anahtar; `.env` teslim paketine girmez |
| rule-based alert | kural tabanlı uyarı | Modelsiz, sabit kurallarla motor çıktısından üretilen uyarı |
| grounding / citation `[S1]` | kaynağa dayandırma / atıf | Asistan yanıtındaki her ifadenin numaralı kaynağa bağlanması; getirilmemiş atıf silinir |
| C2 | C2 yöntemi | ARDDS'nin sıralama yöntemi: ata yayılımlı, IC ağırlıklı eşleştirme |
| C1 (Jaccard) | C1 karşılaştırma yöntemi | Ham terimlerin basit örtüşmesi; yalnız taban çizgisi |
| propagation | yayılım | Hastanın terimlerine üst terimlerinin de eklenmesi |
| normalization (`disease_ic`) | normalizasyon | Skoru hastalığın toplam IC'sinin kareköküne bölme; denendi, seçilmedi |
| ranking | sıralama | Bütün hastalıkları skora göre dizme |
| candidate | aday | Listede gösterilen hastalık |
| differential diagnosis | ayırıcı tanı | Olası tanıların karşılaştırılması |
| gene panel | gen paneli | Hastalıkla ilişkili genlerin listesi |
| `genes_to_disease.txt` | gen-hastalık dosyası | HPO'nun gen-hastalık eşleme dosyası |
| red flag | kırmızı bayrak | Nadir hastalık şüphesini artıran klinik ipucu |
| Argo Delphi 2025 | — | Kırmızı bayrak maddelerinin uyarlandığı uzman uzlaşı çalışması |
| SHA-256 | özet (hash) değeri | Dosyanın değişmediğini gösteren parmak izi |
| release / version | sürüm | Veri dosyasının yayın tarihi (v2026-09-01) |
| Streamlit | — | Arayüzün yazıldığı Python kütüphanesi |
| localhost | yerel bilgisayar | Uygulama yalnız senin bilgisayarında çalışır |

## 4. Değerlendirme (rapor ve sunum) terimleri

| Terim | Türkçe | Açıklama |
| --- | --- | --- |
| Phenopacket Store | — | Yayınlardan derlenmiş, gerçek hasta vaka dosyaları (0.1.27, 10.377 vaka) |
| case | vaka | Bir hastanın bulguları ve doğru tanısı |
| gold standard / label | doğru cevap / etiket | Vakanın gerçek tanısı; sıralama koduna verilmez |
| leakage | sızıntı | Test vakasının, hastalık kaydına kaynak olan yayından gelmesi; sonucu şişirir |
| overlapping | örtüşen | Vakanın yayını HPO anotasyonunda kaynak gösterilmiş |
| publication-disjoint (disjoint) | yayın-ayrık | Vakanın yayını anotasyonlarda kaynak değil; dürüst test |
| PMID | PubMed kimliği | Yayının numarası |
| neuro_disjoint | sinir sistemi, yayın-ayrık | Ana hedef alt kümesi (R3) |
| dev / test split | geliştirme / test bölmesi | Ayar dev'de seçilir; test bir kez skorlanır |
| locked test | kilitli test | Ayarlar dondurulduktan sonra tek seferlik test |
| frozen config | dondurulmuş ayar | Testten önce sabitlenen ayar dosyası |
| ablation | ablasyon | Ayar seçeneklerini tek tek deneyerek etkisini ölçme |
| Top-1 / Top-3 / Top-5 recall | ilk 1 / 3 / 5'te bulma oranı | Doğru tanının ilk N aday içinde olduğu vakaların oranı |
| MRR (Mean Reciprocal Rank) | ortalama ters sıra | Doğru tanının sırasının tersi alınarak ortalaması |
| pessimistic tie ranking | kötümser beraberlik sırası | Aynı skordaki hastalıklarda doğru tanı en sona konur |
| 95% CI (confidence interval) | %95 güven aralığı | Sonucun belirsizlik aralığı |
| Wilson interval | Wilson aralığı | Oranlar için kullanılan güven aralığı yöntemi |
| cluster bootstrap | küme bootstrap'ı | Aynı yayından gelen vakaları birlikte yeniden örnekleyerek aralık hesaplama |
| p95 latency | 95. yüzdelik yanıt süresi | Sorguların %95'inin bu süreden kısa bittiği değer |
| requirement (R1–R9) | gereksinim | Ürünün sağlaması gereken ölçülebilir hedefler |
| PASS / FAIL / PARTIAL | geçti / kaldı / kısmen | Doğrulama kararı |
| quality gate (G0–G5) | kalite kapısı | Aşama geçiş koşulu |
| usability / heuristic review | kullanılabilirlik / sezgisel inceleme | Nielsen ilkelerine göre arayüz incelemesi |

## 5. Sık klinik bulgular: Türkçe → İngilizce HPO terimi

Bu liste uygulamadaki Türkçe arama ve "sık bulgular" listesiyle aynıdır (kaynak: `src/ardds/common_findings.py`; her kimlik `hp.obo` v2026-09-01 ile otomatik test edilir). Listede olmayan bir bulgu için arama kutusuna İngilizce adını yaz.

### Nörolojik ve gelişim

| # | Türkçe | İngilizce HPO terimi (aramada yaz) | HPO kimliği |
| ---: | --- | --- | --- |
| 1 | Nöbet (epileptik nöbet, havale) | Seizure | `HP:0001250` |
| 2 | Global gelişme geriliği | Global developmental delay | `HP:0001263` |
| 3 | Zihinsel yetersizlik (zekâ geriliği) | Intellectual disability | `HP:0001249` |
| 4 | Hafif zihinsel yetersizlik | Mild intellectual disability | `HP:0001256` |
| 5 | Gelişimsel gerileme (kazanılmış becerilerin kaybı) | Developmental regression | `HP:0002376` |
| 6 | Hipotoni (kas tonusu azlığı, gevşek bebek) | Hypotonia | `HP:0001252` |
| 7 | Spastisite (kas sertliği) | Spasticity | `HP:0001257` |
| 8 | Ataksi (denge ve koordinasyon bozukluğu) | Ataxia | `HP:0001251` |
| 9 | Kas güçsüzlüğü | Muscle weakness | `HP:0001324` |
| 10 | Dizartri (konuşma bozukluğu) | Dysarthria | `HP:0001260` |
| 11 | Otistik davranış | Autistic behavior | `HP:0000729` |
| 12 | Serebellar atrofi (beyincik küçülmesi) | Cerebellar atrophy | `HP:0001272` |
| 13 | Mikrosefali (küçük baş) | Microcephaly | `HP:0000252` |
| 14 | Makrosefali (büyük baş) | Macrocephaly | `HP:0000256` |

### Büyüme ve beslenme

| # | Türkçe | İngilizce HPO terimi (aramada yaz) | HPO kimliği |
| ---: | --- | --- | --- |
| 15 | Boy kısalığı | Short stature | `HP:0004322` |
| 16 | Büyüme geriliği (kilo alamama) | Failure to thrive | `HP:0001508` |
| 17 | Beslenme güçlüğü | Feeding difficulties | `HP:0011968` |

### Göz ve kulak

| # | Türkçe | İngilizce HPO terimi (aramada yaz) | HPO kimliği |
| ---: | --- | --- | --- |
| 18 | İşitme kaybı | Hearing impairment | `HP:0000365` |
| 19 | Görme bozukluğu | Visual impairment | `HP:0000505` |
| 20 | Nistagmus (istemsiz göz titremesi) | Nystagmus | `HP:0000639` |
| 21 | Şaşılık | Strabismus | `HP:0000486` |
| 22 | Katarakt | Cataract | `HP:0000518` |
| 23 | Makulada kiraz kırmızısı leke | Cherry red spot of the macula | `HP:0010729` |
| 24 | Rod-koni distrofisi (retinitis pigmentosa) | Rod-cone dystrophy | `HP:0000510` |

### Karın, metabolizma ve kan

| # | Türkçe | İngilizce HPO terimi (aramada yaz) | HPO kimliği |
| ---: | --- | --- | --- |
| 25 | Hepatomegali (karaciğer büyüklüğü) | Hepatomegaly | `HP:0002240` |
| 26 | Splenomegali (dalak büyüklüğü) | Splenomegaly | `HP:0001744` |
| 27 | Hipoglisemi (düşük kan şekeri) | Hypoglycemia | `HP:0001943` |
| 28 | Hiperamonyemi (yüksek amonyak) | Hyperammonemia | `HP:0001987` |
| 29 | Laktik asidoz | Lactic acidosis | `HP:0003128` |
| 30 | Yüksek CK (kreatin kinaz) | Elevated circulating creatine kinase activity | `HP:0003236` |
| 31 | Anemi (kansızlık) | Anemia | `HP:0001903` |
| 32 | Tekrarlayan enfeksiyonlar | Recurrent infections | `HP:0002719` |
| 33 | Malabsorpsiyon (emilim bozukluğu) | Malabsorption | `HP:0002024` |

### Kalp ve böbrek

| # | Türkçe | İngilizce HPO terimi (aramada yaz) | HPO kimliği |
| ---: | --- | --- | --- |
| 34 | Yapısal kalp anomalisi (doğumsal kalp hastalığı) | Abnormal heart morphology | `HP:0001627` |
| 35 | Proteinüri (idrarda protein) | Proteinuria | `HP:0000093` |
| 36 | Böbrek yetmezliği | Renal insufficiency | `HP:0000083` |

### İskelet, yüz ve cilt

| # | Türkçe | İngilizce HPO terimi (aramada yaz) | HPO kimliği |
| ---: | --- | --- | --- |
| 37 | Skolyoz (omurga eğriliği) | Scoliosis | `HP:0002650` |
| 38 | Platispondili (yassı omurlar) | Platyspondyly | `HP:0000926` |
| 39 | Eklem hipermobilitesi (aşırı esnek eklemler) | Joint hypermobility | `HP:0001382` |
| 40 | Damak yarığı | Cleft palate | `HP:0000175` |
| 41 | Hipertelorizm (gözler arası mesafe geniş) | Hypertelorism | `HP:0000316` |
| 42 | Polidaktili (fazla parmak) | Polydactyly | `HP:0010442` |
| 43 | Sindaktili (yapışık parmak) | Syndactyly | `HP:0001159` |
| 44 | Sütlü kahve lekesi (café-au-lait) | Cafe-au-lait spot | `HP:0000957` |

