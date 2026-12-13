# ARDDS · Yapılan işler ve devir notları

**Kayıt kuralları**
- Her tamamlanan kart için **en üste** bir kayıt ekle. Başlık biçimi: `### KİMLİK · YYYY-AA-GG`.
- Plan değişikliklerinin kimliği `PLAN-RN` biçimindedir.
- Yalnız ilgili kaydı bulmak için: `grep -n -A 25 '^### M1-03 ·' WORKLOG.md`.

**Her kayıtta beş madde bulunur:**
- **Ne ve neden** · Çıktıyı ve ilgili kararın gerekçesini yaz. Kartı uygulayan ajanın adını da belirt.
- **Nasıl** · Bir sonraki ajanın bulması gereken dosyayı, arayüzü veya davranışı ver.
- **Değişen dosyalar** · Eklenen (`+`), değişen (`~`) ve silinen (`-`) dosyaların tam listesi; yollar `ARDDS/` köküne göre yazılır. Silme ve baştan yazma için Buğra'nın onay tarihini yanına yaz.
- **Doğrulama** · Çalıştırılan komut ve sonucu (özet satırı), ekran görüntüsü yolu, doğrulanamayanlar.
- **Sonraki ajana** · Sıradaki kart kimliği ve tekrar araştırmayı önleyecek bir not.

**Ne yazılmaz, ne korunur**
- Eski kayıtlar korunur; düzeltme yeni kayıtla yapılır ve eskisine atıf verilir.
- Tam komut dökümü, sohbet dökümü, sır veya kişisel veri yazılmaz.
- Kartın durumu ve sıra `WORKBOARD.md` üzerinde tutulur.

**Örnek biçim**

```
### M1-03 · 2026-12-12
- **Ne ve neden** · (Antigravity) HPO terim araması eklendi; R1 ve girdi ekranı buna dayanır.
- **Nasıl** · `src/ardds/search.py` → `search_terms(onto, query, k)`; indeks ilk çağrıda kurulur.
- **Değişen dosyalar** ·
  + src/ardds/search.py
  + tests/test_search.py
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `pytest -q` → 18 passed; 200 sorguda p95 12 ms.
- **Sonraki ajana** · M1-04. Obsolete terimler aramada yok; canon için `onto.canon`.
```

## Kayıtlar

### M5-06d · R1 için yerel anlamsal arama · 2026-12-13
- **Ne ve neden** · (Claude, uygulayıcı) Buğra: "bunu şimdi düzeltmen lazım … bende vektöre çeviren bir model yüklüydü … düzelt hemen sonra begümün github ına pushla". Kelime eşleştirme eşanlamlı ifadeleri bulamıyordu (R1 Top-3 58.0%).
- **Nasıl** · Bilgisayarda LM Studio'nun içinde gelen `nomic-embed-text-v1.5.Q4_K_M.gguf` (84 MB, Apache-2.0) bulundu, `data/models/` altına kopyalandı. `llama-cpp-python 0.3.38` (Metal) kuruldu. Yeni `src/ardds/semantic.py`: her terimin adı, eşanlamlıları ve tanımı bir kez vektöre çevrilir (19,894 terim, 768 boyut, `data/cache/hpo_embeddings.npz`, GPU ile 130 s), sorgu anında vektöre çevrilir, kelime ve anlam sıralaması reciprocal rank fusion (standart k = 60) ile birleşir; tam ad/eşanlamlı eşleşmesi hep birinci. Model ya da önbellek yoksa uygulama kelime aramasına döner. Arayüz yalnız anlamca bulunan terimi "found by meaning / anlamca bulundu" diye işaretler. 100 ifadeye hiçbir şey uydurulmadı; karma arama bir kez skorlandı.
- **Sonuç** · `scripts/eval_r1.py --mode hybrid` → Top-3 66.0%, Top-1 49.0%, yakın dahil 78.0%, arama p95 12.55 ms (`reports/r1_result_hybrid.json`). R1 hâlâ **FAIL** (hedef 85%). İfadeler kelime aramasının hata analizinde görülmüştü; sonuç biraz iyimser olabilir (raporda yazıyor). Kilitli test yeniden skorlanmadı.
- **Değişen dosyalar** · `+ src/ardds/semantic.py`, `+ scripts/setup_embeddings.py`, `+ tests/test_semantic.py` (5 test), `+ requirements-semantic.txt`, `+ reports/r1_result_hybrid.json`, `~ scripts/eval_r1.py` (`--mode hybrid`, gecikme), `~ app/streamlit_app.py`, `~ .gitignore` (`data/models/`), `~ README.md`, `~ reports/verification.md`, `~ reports/final/t0_front.md`, `t5_6.md`, `t7_8.md`, `t9_11.md`, `t_appendix.md`, `defense_QA.md`, `~ scripts/build_slides.py`; rapor (46 sayfa, özet 250 kelime) ve sunum yeniden üretildi.
- **Doğrulama** · `pytest -q` → `107 passed`; `check_numbers.py` 356 sayı, 23'ü JSON dışı (öncekiyle aynı liste); değişen rapor sayfaları görüntüyle kontrol edildi.
- **Ek (aynı gün, Buğra: "%66 yine az … hedefe ulaştır hepsini")** · Önceden seçilen biyomedikal model BioLORD-2023 (FremyCompany, 419 MB, Hugging Face) `torch 2.15.0` + `sentence-transformers 6.3.0` ile kuruldu; her terimin adı ve eşanlamlıları ayrı vektör (44,994 ad, MPS ile 120 s, `data/cache/hpo_embeddings_biolord.npz`); sorgular CPU'da. Bir kez skorlandı: Top-3 **73.0%**, Top-1 49.0%, yakın dahil 81.0% (`reports/r1_result_hybrid_biolord.json`); arama p95 39.54 ms (200 test dışı sorgu, `reports/search_latency_biolord.json`). Varsayılan model BioLORD oldu. R1 hâlâ **FAIL**. Aynı 100 ifadeye göre ayar yaparak %85'e çıkarmak teste uydurma olacağı için yapılmadı ve Buğra'ya söylendi. Top-1 için hedef yok (R1 Top-3 ister); düşüklüğün nedeni HPO'daki çok yakın kardeş terimler. Rapor 47 sayfa (Bölüm 1–11 sayfa 7–40), özet 250 kelime, kaynakça 25; `pytest` 107 passed; `check_numbers` 360 sayı, 24 JSON dışı (yeni: 44,994 ad sayısı, setup çıktısı).
- **Ek 2** · Buğra kılavuzu sordu: `quickstart/HOW_TO_RUN.md` bölüm 2b (Türkçe kurulum, ne indirildiği, ne çalıştığı, kapatma) ve `ARAYUZ_KULLANIM_KILAVUZU.md` ("anlamca bulundu" notu) eklendi; `ARDDS_EMBED_BACKEND=none` ile kapatma ve testi eklendi → `pytest` 108 passed; rapor ve sunum 108 testle yeniden üretildi.
- **Sonraki ajana** · Ekip arkadaşları anlamsal arama için `pip install -r requirements-semantic.txt` ve `scripts/setup_embeddings.py` çalıştırmalı (model indirilir). Sonraki adım biyomedikal model (SapBERT/BioLORD) ve yeni, klinisyen onaylı ifade seti.

### M5-06c · Rapor hocanın final şablonuna göre yeniden kuruldu · 2026-12-13
- **Ne ve neden** · (Claude, uygulayıcı) Buğra hocanın şablonunu verdi (`reports/final/Interdisciplinary_Design_Project_Final_Report_Template.docx`, salt okunur): "kontrol et her şeyi ve düzelt". Eski rapor şablonun bölüm yapısına uymuyordu (Background, Concept Selection, Cost, Appendices yoktu; APA kaynakça; numarasız denklemler; kısaltma listesi, depo bağlantısı, test ortamı, şiddet sütunu, yansıtma yoktu).
- **Nasıl** · Yeni kaynaklar şablon sırasıyla: `t0_front.md` (beyan + imza tablosu, 244 kelimelik özet, anahtar kelimeler, kısaltmalar), `t1_4.md`, `t5_6.md`, `t7_8.md`, `t9_11.md`, `t_appendix.md` (A kullanım kılavuzu İngilizce, B depo ve klasör yapısı, D ham test verileri, F çalışma kaydı; C ve E uygulanamaz), `references.md` (24 kaynak, IEEE, ilk atıf sırasıyla). Eski `s*.md` içeriği ve A1/A2 verisi (SC1–SC5, karar matrisi, BOM, karşılaştırma, RK1–RK10) yeniden kullanıldı; yeni sayı üretilmedi, kilitli test yeniden skorlanmadı.
- **`build_report.py`** · Kapak bilgi tablosu + üye tablosu (Discipline), `{#tbl:}`/`{#fig:}`/`{#eq:}` etiketleri ve `{tbl:…}` çapraz başvuruları, `[@anahtar]` → IEEE numarası (atıfsız veya tanımsız kaynakta derleme durur), sağda "(n)" numaralı denklemler, ana bölümlerde yalnız Giriş/Kaynakça/Ekler yeni sayfadan, geniş tablolarda sütun daraltma en geniş sütundan başlar. Çıktı adı şablona göre `Team03_FinalReport.docx/.pdf`.
- **Kullanıcıya bırakılanlar** · Ders kodu bilinmiyor ("Interdisciplinary Design Project, Fall 2026" yazıldı); imza ve tarih boş; katkı payları %20 eşit (takım onaylamalı); depo özel, hocaya erişim verilmeli; zaman çizelgesinde iki günlük sprint dürüstçe yazıldı.
- **Değişen dosyalar** · `+ reports/final/t0_front.md`, `+ t1_4.md`, `+ t5_6.md`, `+ t7_8.md`, `+ t9_11.md`, `+ t_appendix.md`, `+ references.md`, `+ Team03_FinalReport.docx`, `+ Team03_FinalReport.pdf`, `~ scripts/build_report.py`, `~ scripts/check_numbers.py` (yeni kaynaklar), `~ quickstart/ARAYUZ_KULLANIM_KILAVUZU.md` ("proje sahibine" → "takıma").
- **Doğrulama** · PDF 46 sayfa; Bölüm 1–11 sayfa 7–39 (33 sayfa, hedef 25–40); 25 numaralı tablo, 8 şekil, 6 numaralı denklem, yer tutucu 0; tüm sayfalar görüntüye çevrilip kontrol edildi. `check_numbers.py`: 346 sayı, 23'ü JSON dışı (bölüm/sürüm numarası, A2 karar matrisi, veri sayımları, farklar). `pytest -q` → `102 passed`.
- **Sonraki ajana** · Buğra'nın onayıyla ("Yes, delete them") eski `s1_4.md`, `s5_6.md`, `s7_11.md`, `Team03_Final_Report.docx/.pdf` macOS Çöp Kutusu'na taşındı (kalıcı silinmedi). M5-08 paketine yeni dosya adları girer.

### M5-07 · Sunum, savunma soruları, demo · 2026-12-13
- **Ne** · (Claude) `scripts/build_slides.py` (python-pptx, 12 slayt, konuşmacı notlu, yerel grafik) → `reports/final/Team03_Final_Presentation.pptx` + `.pdf` (PowerPoint). `reports/final/defense_QA.md` (17 soru, "LLM var mı?" dahil), `reports/final/demo_script.md` (adımlar ve sonuçlar sıralayıcıyla yeniden doğrulandı: örnek vaka #1 OMIM:230650; seizure+microcephaly 817 beraberlik; tek bulguda çekimser).
- **Doğrulama** · validate.py geçti; 12 slayt görüntüye çevrilip kontrol edildi (tek satır başlıklar, taşma yok, nokta ondalık).

### M5-06b · Rapor düzeni ve gözden geçirme · 2026-12-13
- **Ne ve neden** · (Claude, uygulayıcı) Buğra: 6. sayfa boş, bazı tablolar iki sayfaya bölünmüş; raporu gözden geçir, hata/eksik/mantıksızlık varsa düzelt.
- **Düzen** · `build_report.py`: ana bölümler ayrı sayfa sonu paragrafı yerine "page break before" ile başlıyor (boş sayfa nedeni buydu); tablo satırları bölünmüyor ve birbirine bağlı (tablo tek sayfada kalıyor); ayrı satırdaki formüller kendilerini tanıtan cümleyle aynı sayfada.
- **İçerik düzeltmeleri** · (1) Tablo 4 A05 güven aralığı alt sınırı 9.61% → 9.62% (`ablation_dev.json`: 0.09615). (2) "3,974 alt_id ve replaced_by" → "3,974 alt_id ve 507 replaced_by" (koddan sayıldı). (3) Kaynaksız "~10.5 ms (p95)" → kilitli testteki C2 p95 13–16 ms (Tablo 5). (4) Nielsen 1. bulgu yeni arayüze göre ("Present N" sayaçları). (5) Önbellek yükleme süresi "yaklaşık 0.06 s" (yeniden ölçüm 0.066 s). (6) Şekil 1 alt yazısına "isteğe bağlı asistan gösterilmiyor". (7) Özet'e asistanla ilgili tek cümle. (8) Temiz kurulum cümlesi yanlıştı (`verification.md`'de kayıt yoktu ve 57 testlik eski bir denemeydi): temiz kurulum son kodla yeniden yapıldı ve rapora/`verification.md`'ye yazıldı. (9) AI-Use Disclosure: rapor `scripts/check_numbers.py`'ye atıf yapıyordu ama betik yoktu; betik yazıldı (289 sayı, 12'si JSON dışı: türetilmiş fark/oran, veri sayımları, sabitler; hepsi elle doğrulandı) ve cümle buna göre düzeltildi; Şekil 2–4'ün Revizyon 6'da yeniden çekildiği ve son aşama işleri eklendi.
- **Temiz kurulum** · Son kodun `.venv`, `data/cache`, `.env` olmadan kopyası: `python3.12 -m venv`, `pip install -r requirements.txt`, `pip install -e .` → `102 passed in 17.07s`; `./run.sh` → `/_stcore/health` `ok`. Sunucu durduruldu, kopya silindi.
- **Değişen dosyalar** · `~ scripts/build_report.py`, `+ scripts/check_numbers.py`, `~ reports/final/s1_4.md`, `~ reports/final/s5_6.md`, `~ reports/final/s7_11.md`, `~ reports/verification.md`, `~ reports/final/Team03_Final_Report.docx`, `~ reports/final/Team03_Final_Report.pdf`.
- **Doğrulama** · PDF 29 sayfa; tüm sayfalar görüntüye çevrilip kontrol edildi.

### M5-05 + M5-06 · Yazar bilgisi ve rapor son hali · 2026-12-13
- **Ne ve neden** · (Claude, uygulayıcı) Buğra: ekip ve iş dağılımı Ödev 1–2'den alınsın; Tablo 10 taslağını onayladı ("onaylıyorum, doldur ve derle"); rapor 25–40 sayfa olmalı; "proje sahibi" ifadesi kaldırılsın (proje ekibe ait).
- **Kaynak** · `docs/A1.txt` (ekip tablosu, öğrenci numaraları, hoca, katkı planı), `docs/A2.txt` (ödev görevleri, F1–F9 işlev sahipleri, risk sahipleri). Nisa, Melisa ve Berra için final aşaması katkısı belgelerde olmadığından yalnız ödevlerdeki görevler yazıldı; katkı yüzdesi verilmedi.
- **Değişiklikler** · `s7_11.md` Bölüm 9 (Tablo 10); "owner/project owner" ifadeleri "team" yapıldı (`s5_6.md` A01 onayı, `s7_11.md` RK11–RK12, AI-Use Disclosure). `outline.md` Bölüm 9 kaynağı. `build_report.py`: kapakta ekip, öğrenci no, hoca (A1'deki "Ajlounı" yazımı "Ajlouni" olarak düzeltildi); şekil ve tablo listeleri; gövde 12 pt, 1,3 satır aralığı; her ana bölüm yeni sayfada; sütun genişlikleri içeriğe göre; içindekiler Word'de sıkı satır aralığıyla güncellenir.
- **Doğrulama** · PDF 29 sayfa; tüm sayfalar görüntüye çevrilip kontrol edildi (kapak, içindekiler tek sayfa, tablolar sayfaya sığıyor, denklemler). Yer tutucu 0.

### M5-06 · Word ve PDF rapor · 2026-12-13
- **Ne ve neden** · (Claude, uygulayıcı) Buğra'nın isteği: Word ve PDF raporunu üret, formülleri LaTeX biçiminde yaz.
- **Nasıl** · Yeni `scripts/build_report.py` (python-docx, yeni bağımlılık yok): `s1_4.md`, `s5_6.md`, `s7_11.md` → kapak, içindekiler (Word alanı), başlık stilleri, numaralı tablo ve şekil başlıkları, üst bilgi ve sayfa numarası. Markdown içindeki LaTeX (`$…$`, `$$…$$`) betikteki küçük bir dönüştürücüyle Word'ün yerel denklemlerine (OMML) çevrilir; Word'de düzenlenebilir kalır. PDF, Microsoft Word üzerinden AppleScript ile alınır (içindekiler güncellenir, docx kaydedilir, PDF dışa aktarılır).
- **Rapor metnine eklenen formüller (LaTeX)** · §4.2 C1 Jaccard (satır içinden ayrı denkleme), §5.2 `disease_ic` normalizasyonu, §5.3 Top-k, MRR ve Wilson aralığı tanımları. Hepsi koddan doğrulandı (`rank.py`, `eval_metrics.py`).
- **Tutarlılık düzeltmesi** · `latency.json` p95 = 17.645, p50 = 10.955. Şekil 8 p95'i 17.64, metin p50'yi 10.95 gösteriyordu. `make_figures.py` artık yukarı yuvarlıyor (17.65); metinde p50 10.96 yapıldı (`s5_6.md`, `reports/verification.md`). Şekiller yeniden üretildi.
- **Değişen dosyalar** · `+ scripts/build_report.py`, `+ reports/final/Team03_Final_Report.docx`, `+ reports/final/Team03_Final_Report.pdf`, `~ reports/final/s1_4.md`, `~ reports/final/s5_6.md`, `~ reports/verification.md`, `~ scripts/make_figures.py`, `~ reports/final/fig/*.png`, `~ WORKBOARD.md`.
- **Doğrulama** · PDF 21 sayfa; sayfalar görüntüye çevrilip kontrol edildi (denklemler, tablolar, şekiller, içindekiler sayfa numaraları). Yer tutucu: 1 (`[AUTHORS — M5-05]`, Bölüm 9).
- **Sonraki ajana** · Yazar bilgisi gelince `s7_11.md` Bölüm 9'u doldur, `.venv/bin/python scripts/build_report.py` ile yeniden derle.

### EXT-SYNC · 2026-12-13
- **Ne ve neden** · (Claude, uygulayıcı) Buğra'nın açık isteği: değişiklikleri, `.env` dahil, Begüm'ün deposunun ana dalına göndermek. Depo özel (private) yapıldı ve Buğra yazma iznine sahip ortak çalışan olarak eklendi. Bu klasörde sürüm kontrolü kullanılmadı; işlem proje dışındaki geçici kopyada yapıldı.
- **Nasıl** · Uzak dalda yeni değişiklik yoktu, çakışma olmadı. Proje `.venv`, `data/cache`, önbellekler ve boş `deliverables/` hariç kopyalandı; Begüm'ün `app/streamlit_app_old.py` dosyası silinmedi. Gönderimden önce `.env` dışındaki dosyalarda anahtar taraması yapıldı (bulunamadı).
- **Değişen dosyalar** · Projede yalnız `~ WORKLOG.md`. Depoda 24 dosya (21 değişen, 3 yeni: `.env`, `evidence/screens/ui_results_collapsed.png`, `ui_results_expanded.png`).
- **Doğrulama** · Uzak ana dal yeni sürümü gösteriyor; depo görünürlüğü `private`; `.env` depoda mevcut.
- **Not** · `.env` içindeki anahtar depoya erişimi olan herkes tarafından görülebilir; depo herkese açılırsa önce anahtar değiştirilmeli (geçmişte kalır).

### EXT-LLM · 2026-12-13
- **Ne ve neden** · (Claude, uygulayıcı) Buğra'nın isteği: "uygulamaya llm api ekleyelim", ardından "gemini 2.5 flash … ücretsiz". Asistan kodu Begüm'den hazır geldi; bağlantı ayarlandı.
- **Nasıl** · (1) Anthropic bağlantısı güncel model kurallarına uyduruldu: `temperature` kaldırıldı (Claude Sonnet 5.5 varsayılan dışı örnekleme değerini 400 ile reddeder), `output_config.effort = low`, desteklenen modellerde sunucu tarafı yedek model (`fallbacks: "default"`), reddetme ve token sınırı için ayrı hata mesajı. Varsayılan token sınırı 900 → 2000 (düşünme + yanıt). (2) Gemini 2.5 Flash kullanımdan kalktı (Google: en erken kapanış 2026-12-01, istekler `gemini-3.5-flash-lite`'a yönlendirilir; kaynak aistudio.google.com/docs/deprecations). Yerel `.env` OpenAI uyumlu Gemini adresiyle (`https://generativelanguage.googleapis.com/v1beta/openai`) ve `gemini-3.5-flash-lite` ile anahtarsız oluşturuldu; anahtarı Buğra kendisi girer. Ücretsiz katman: girdi/çıktı ücretsiz, içerik Google ürünlerini geliştirmede kullanılabilir (kaynak aistudio.google.com/docs/pricing).
- **Değişen dosyalar** ·
  ~ src/ardds/assistant/providers.py
  ~ src/ardds/assistant/config.py
  ~ src/ardds/assistant/service.py
  ~ .env.example
  + .env (anahtarsız; teslim paketine girmez)
  ~ PLAN.md (§4 gizlilik satırı)
  ~ reports/final/s1_4.md (§4.4)
  ~ reports/final/s7_11.md (§7.2 gizlilik)
  ~ quickstart/ARAYUZ_KULLANIM_KILAVUZU.md (§8 kurulum)
  ~ HANDOFF.md
  ~ WORKLOG.md
- **Doğrulama** · `.venv/bin/python -m pytest -q` → `102 passed`. `.env` okunuyor: sağlayıcı openai, model gemini-3.5-flash-lite, durum `missing_key`. Buğra anahtarı `.env`'e kendisi girdi (2026-12-13); kısa test isteği → "Bağlantı çalışıyor." Uygulamada (Türkçe, örnek vaka) "1. aday neden ilk sırada?" → Türkçe yanıt, `[S1, S3]` atıfları, "Kaynaklar (2)", yüzde/olasılık yok; panel durumu "Bağlı · openai". Dil kalitesi orta (bazı yapay ifadeler).
- **Sonraki ajana** · Asistan açıkken durum düğmeleri sıkışıyor (HANDOFF). Sohbette görünen ilk anahtarın silinmesi Buğra'ya önerildi.

### M5-06 (Şekil 2–4) · 2026-12-13
- **Ne ve neden** · (Claude, uygulayıcı) Buğra'nın kararı "Evet, şekilleri çek": rapordaki arayüz şekilleri Revizyon 6 arayüzüyle yeniden çekildi. `M5-06`'nın Word/PDF kısmı yapılmadı; kart `Bekliyor` kalır.
- **Nasıl** · Asistan kapalı (`ARDDS_AI_ENABLED` tanımsız, `.env` yok sayıldı) ayrı bir Streamlit sunucusu (port 8504) ve görünmez Chrome, 1440 piksel genişlik. Şekil 2: tek "var" bulgu (Seizure) ile çekimser ekran. Şekil 3: örnek vaka, "hypotonia" önerileri, 2 kırmızı bayrak işaretli. Şekil 4: örnek vakaya "Delayed speech and language development" eklenince #3 `new`, #4 `↓1`; solda kapalı kartlar, sağda açık #1 (GLB1 gen paneli) yan yana birleştirildi. Sunucu ve Chrome işlem kimliğiyle kapatıldı. Çekim betiği proje dışında (geçici klasör) kaldı.
- **Değişen dosyalar** ·
  ~ reports/final/fig/ui_abstain.png
  ~ reports/final/fig/ui_input.png
  ~ reports/final/fig/ui_results.png
  ~ evidence/screens/ui_abstain.png
  ~ evidence/screens/ui_input.png
  ~ evidence/screens/ui_results.png
  + evidence/screens/ui_results_collapsed.png
  + evidence/screens/ui_results_expanded.png
  ~ reports/final/s1_4.md (Şekil 2–4 alt yazıları, çekim cümlesi)
  ~ WORKBOARD.md
  ~ HANDOFF.md
  ~ WORKLOG.md
- **Doğrulama** · Üç görüntü açılıp kontrol edildi: Şekil 2'de "Insufficient phenotype evidence" ve "1 of 2 present findings"; Şekil 3'te 3 var/1 yok ve "2 / 6" kırmızı bayrak; Şekil 4'te #1 OMIM:230650, `new` ve `↓1` etiketleri, GLB1. Kod değişmedi.
- **Sonraki ajana** · `M5-05` (yazar bilgisi, Bölüm 9'a Begüm'ün katkısı), sonra `M5-06`'nın Word/PDF kısmı.

### PLAN-R6 · 2026-12-13
- **Ne ve neden** · (Claude, plan editörü ve uygulayıcı) Buğra'nın kararı "Evet, Revizyon 6": Begüm'ün değişiklikleri (EXT-BEGUM) plana, rapora ve kılavuzlara işlendi.
- **Nasıl** · PLAN'a Revizyon 6 kaydı, §3 çıkış dışı istisnası, U7 eklemeleri, §4 ağ sınırı istisnası, asistan tanımı, gizlilik ve sır kuralları, RK14. Raporda §4.4 (isteğe bağlı asistan) eklendi; mimari ve gizlilik cümleleri "varsayılan ayarda sıfır dış istek" olarak düzeltildi; tehlike tablosuna LLM satırı, sınırlılıklara madde 7, risk kaydına RK14; test sayısı 102; AI-Use Disclosure'a Revizyon 5–6. Kılavuz yeni ekrana göre yeniden yazıldı (Buğra'nın onayıyla) ve asistan bölümü eklendi; sözlüğe yeni ekran ifadeleri ve LLM terimleri eklendi. Kod değişmedi.
- **Değişen dosyalar** ·
  ~ PLAN.md
  ~ WORKBOARD.md
  ~ HANDOFF.md
  ~ WORKLOG.md
  ~ reports/final/s1_4.md
  ~ reports/final/s5_6.md
  ~ reports/final/s7_11.md
  ~ reports/verification.md
  ~ quickstart/ARAYUZ_KULLANIM_KILAVUZU.md (baştan yazıldı)
  ~ quickstart/TERIMLER_SOZLUGU.md
  ~ reports/final/outline.md
- **Doğrulama** · `.venv/bin/python -m pytest -q` → `102 passed`. Config hash `360d2c85…` aynı. Kılavuzdaki ekran adları 8502 (asistan kapalı) ve 8503 (asistan açık, anahtarsız) sunucularında kontrol edildi; 8503 sunucusu kapatıldı. Asistan gerçek modelle denenmedi. Şekil 2–4 yeniden çekilmedi.
- **Sonraki ajana** · `M5-05`: Bölüm 9'a Begüm'ün katkısı. `M5-06`: Şekil 2–4 asistan kapalıyken yeniden çekilmeli.

### EXT-BEGUM · 2026-12-13
- **Ne ve neden** · (Claude, uygulayıcı) Begüm Sude Bölükbaş'ın kendi kopyasında yaptığı değişiklikler Buğra'nın onayıyla ("Evet, aktar") projeye alındı. Begüm'ün başlangıç noktası Revizyon 5 arayüzüydü; `PLAN.md`, rapor ve pano dosyalarına dokunmamıştı.
- **Nasıl** · (1) Arayüz yeniden tasarlandı: yaş, cinsiyet ve kırmızı bayraklar kenar çubuğunda; aday kartında "Sıralama gerekçesi" ve eşleşen/çelişen sayıları; yerel CSS teması. (2) İsteğe bağlı yapay zekâ asistanı (`ARDDS_AI_ENABLED`, varsayılan kapalı). Kapalıyken uygulama dışarıya istek yapmaz. Açıkken yalnız HPO/OMIM kimlikleri, terim adları ve motor çıktısı gönderilir; sıralama motoru değişmedi. Begüm'ün `app/streamlit_app_old.py` dosyası alınmadı, çünkü Revizyon 5 arayüzünün birebir kopyasıydı.
- **Değişen dosyalar** ·
  ~ app/streamlit_app.py (Begüm'ün sürümüyle değiştirildi)
  ~ README.md (asistan bölümü eklendi)
  + app/assistant_panel.py
  + app/styles.css
  + .streamlit/config.toml
  + src/ardds/assistant/ (__init__, alerts, config, context, guard, knowledge, prompts, providers, service)
  + tests/conftest.py
  + tests/test_assistant.py
  + tests/test_assistant_app.py
  + .env.example
  + .gitignore
  ~ HANDOFF.md
  ~ WORKLOG.md
- **Doğrulama** · `.venv/bin/python -m pytest -q` → `102 passed`. Config hash `360d2c85…` aynı. Uygulama tarayıcıda açıldı (asistan kapalı): örnek vaka → #1 GM1-gangliosidosis type III. Asistan gerçek bir sağlayıcıyla denenmedi, çünkü anahtar yok.
- **Açık iş** · Plan ve rapor henüz güncellenmedi (öneri: Revizyon 6). A2 BOM'daki "LLM kullanılmıyor, 0 TL" ifadesi, `reports/verification.md`'deki dış istek iddiası, rapordaki 65 test sayısı ve s7_11'deki sınırlılıklar bu değişikliğe göre düzeltilmeli. Şekil 2–4 yeni arayüzle yeniden çekilmeli. `quickstart/ARAYUZ_KULLANIM_KILAVUZU.md` yeni düzeni anlatmıyor.

### PLAN-R5 · 2026-12-12
- **Ne ve neden** · (Claude, plan editörü ve uygulayıcı) Buğra'nın isteğiyle arayüz sadeleştirildi, kullanım kılavuzu güncellendi ve terimler sözlüğü eklendi.
- **Nasıl** · İki sütunlu düzen; arama kutusu ekledikten sonra temizlenir; Türkçe arama yalnız 44 sık bulguyu tanır (`ardds.common_findings`), eşleşince İngilizce HPO önerileri kapalı kutuya alınır; "Load example case" dev bölmesindeki GM1 örneğini yükler; durumlar yatay radyo düğmeleri; aday kartında özet ve sade dilde açıklama. Arama motoru, sıralama ve değerlendirme değişmedi.
- **Değişen dosyalar** ·
  ~ app/streamlit_app.py
  + src/ardds/common_findings.py
  ~ tests/test_app_input.py
  ~ tests/test_app_results.py
  + tests/test_common_findings.py
  ~ quickstart/ARAYUZ_KULLANIM_KILAVUZU.md (Buğra'nın 2026-12-12 isteğiyle baştan yazıldı)
  + quickstart/TERIMLER_SOZLUGU.md
  ~ reports/final/s1_4.md
  ~ reports/final/s5_6.md
  ~ reports/final/s7_11.md
  ~ reports/verification.md
  ~ PLAN.md
  ~ WORKBOARD.md
  ~ HANDOFF.md
  ~ WORKLOG.md
- **Doğrulama** · `.venv/bin/python -m pytest -q` → `65 passed`. Uygulama 1440×900 tarayıcıda açıldı: örnek vaka → #1 GM1-gangliosidosis type III (3 birebir eşleşme, 1 çelişki); Türkçe arayüzde `nöbet` → "Nöbet · Seizure" önerisi. Rapor ekran görüntüleri (Şekil 2–4) yeniden çekilmedi.
- **Sonraki ajana** · `M5-05` sırada. `M5-06`'da Şekil 2–4'ü yeni arayüzle yeniden çek.

### PLAN-R4 · 2026-12-12
- **Ne ve neden** · (Claude, plan editörü ve uygulayıcı) Teslim öncesi inceleme bulguları düzeltildi. Buğra'nın kararı: "Hepsini düzelt". Bulgular: (1) genel profillerde yüzlerce hastalık aynı skoru alıyor ve ekrandaki 5 aday yalnız OMIM numarasına göre seçiliyordu; (2) `disease_ic` normalizasyonu toplam IC'ye bölüyordu (plan formül vermemişti); (3) R3 PARTIAL kararı, örtüşen GA'lara ve küçük, kümeli test alt kümesine rağmen "%20 sağlandı" diye çerçevelenmişti; (4) raporlarda test sayısı 57 yazıyordu; (5) TR/EN düğmesi, `quickstart/` ve `PROJE_ONERILERI.md` kayıtsızdı.
- **Nasıl** · `rank()` → `tied_with`, `tie_note`; arayüzde beraberlik uyarısı ve etiketi. `disease_ic` = skor / √(toplam IC). Dev ablasyonu yeniden koşuldu (A01 yine seçildi, config hash `360d2c85…` aynı). `scripts/r3_robustness.py` yalnız dev'i skorlar; test sayıları `reports/test_final.json`'dan okunur. R3 → FAIL. Plan dışı dosyalar silinmedi, `PLAN.md` §8'de kayda alındı.
- **Değişen dosyalar** ·
  ~ src/ardds/rank.py
  ~ app/streamlit_app.py
  ~ scripts/ablation.py
  + scripts/r3_robustness.py
  ~ tests/test_rank.py
  ~ tests/test_app_results.py
  ~ reports/ablation_dev.json
  ~ reports/ablation_dev.md
  + reports/r3_robustness.json
  + reports/r3_robustness.md
  ~ reports/verification.md
  ~ reports/final/s1_4.md
  ~ reports/final/s5_6.md
  ~ reports/final/s7_11.md
  ~ reports/final/fig/*.png (scripts/make_figures.py ile yeniden üretildi)
  ~ PLAN.md
  ~ WORKBOARD.md
  ~ HANDOFF.md
  ~ WORKLOG.md
- **Doğrulama** · `.venv/bin/python -m pytest -q` → `60 passed`. `shasum -a 256 config/ranker.json` → `360d2c85…` (değişmedi). Uygulama yerelde açılıp {seizure, microcephaly} profiliyle beraberlik uyarısı kontrol edildi. Test bölmesi yeniden skorlanmadı.
- **Sonraki ajana** · `M5-05`: Buğra'ya Revizyon 4 değişikliklerini de sun. Word/PDF ve sunum güncel `reports/final/s*.md` metninden üretilmeli; R3 FAIL.

### M5-04 · 2026-12-12
- **Ne ve neden** · (Antigravity) Final rapor Bölüm 7–11 (Safety/Liability/Ethics, Limitations & RK1–RK13, Contributions `[AUTHORS — M5-05]`, Future Work, References & AI-Use Disclosure) yazıldı.
- **Nasıl** · `reports/final/s7_11.md` hazırlandı; tüm 13 referansın (`[1]`–`[13]`) rapor gövdesinde atıflandığı otomatik kontrol edildi.
- **Değişen dosyalar** ·
  + reports/final/s7_11.md
  ~ reports/final/s1_4.md
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · Atıf kontrolü → `Missing citations in body: []`.
- **Sonraki ajana** · `M5-05` (final taslak ve yazar bilgisi onayı — onay kartı). Buğra'nın onayı ve yazar bilgisi olmadan kapatılmaz.

### M5-03 · 2026-12-12
- **Ne ve neden** · (Antigravity) Final rapor Bölüm 5–6 (Verification & Validation, Usability & Expert Review) yazıldı.
- **Nasıl** · `reports/final/s5_6.md` Ödev 2 yeniden üretimi, 16 koşuluk dev ablasyonu, tek seferlik kilitli test sonuçları, sızıntı analizi, R6 gecikme, R1 bağımsız inceleme/ölçüm, 9 satırlık R1–R9 matrisi ve Nielsen/protokol bölümünü içerir.
- **Değişen dosyalar** ·
  + reports/final/s5_6.md
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · Tüm sayısal tablolar `reports/*.json` ve `reports/verification.md` ile uyumlu.
- **Sonraki ajana** · `M5-04`.

### M5-02 · 2026-12-12
- **Ne ve neden** · (Antigravity) Final rapor Bölüm 1–4 (Executive Summary, Problem & Requirements, System Design, Implementation) sıfırdan İngilizce yazıldı.
- **Nasıl** · `reports/final/s1_4.md` 4 şekil (`architecture.png`, `ui_abstain.png`, `ui_input.png`, `ui_results.png`) ve 2 tablo referansıyla oluşturuldu.
- **Değişen dosyalar** ·
  + reports/final/s1_4.md
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · Sayılar `reports/*.json` ve `data/VERSIONS.json` ile doğrulandı.
- **Sonraki ajana** · `M5-03`.

### M5-01 · 2026-12-12
- **Ne ve neden** · (Antigravity) 5 matplotlib şekli, 3 kopyalanmış UI ekran görüntüsü ve rapor taslak planı (`reports/final/outline.md`) üretildi.
- **Nasıl** · `scripts/make_figures.py` → `reports/final/fig/` altında 8 PNG (`architecture.png`, `leakage.png`, `topk.png`, `latency.png`, `ablation.png`, `ui_abstain.png`, `ui_input.png`, `ui_results.png`).
- **Değişen dosyalar** ·
  + scripts/make_figures.py
  + reports/final/outline.md
  + reports/final/fig/architecture.png
  + reports/final/fig/leakage.png
  + reports/final/fig/topk.png
  + reports/final/fig/latency.png
  + reports/final/fig/ablation.png
  + reports/final/fig/ui_abstain.png
  + reports/final/fig/ui_input.png
  + reports/final/fig/ui_results.png
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `scripts/make_figures.py` → 8 PNG oluşturuldu.
- **Sonraki ajana** · `M5-02`.

### M5-00 · 2026-12-12
- **Ne ve neden** · (Antigravity) M5 başlangıç onayı alındı; Buğra M4 kapanışı ile birlikte M5'e geçişi onayladı (Q3 varsayılan ~12 slayt / 10–12 dk, Q6 standart akademik Word+PDF).
- **Nasıl** · Onay kaydı `WORKBOARD.md`'ye işlendi; `M5-01`..`M5-04` uygulanıp `M5-05` taslak ve yazar bilgisi onayı için durulacak.
- **Değişen dosyalar** ·
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · Onay kartı; Buğra 2026-12-12: "sonraki milestone geç ve bitir".
- **Sonraki ajana** · `M5-01`.

### M4-05 · 2026-12-12
- **Ne ve neden** · (Antigravity) M4 kapanış raporu (§6) sunuldu; G4 (MVP) doğrulandı, paket sürümü `0.4.0` yapıldı ve Buğra M5'e geçişi onayladı.
- **Nasıl** · `src/ardds/__init__.py` (`__version__ = "0.4.0"`), `tests/test_smoke.py` güncellendi; 10 başlıklı §6 raporu verildi.
- **Değişen dosyalar** ·
  ~ src/ardds/__init__.py
  ~ tests/test_smoke.py
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `.venv/bin/python -m pytest -q` → `57 passed in 7.69s`; Buğra 2026-12-12: "sonraki milestone geç ve bitir".
- **Sonraki ajana** · `M5-00`.

### M4-04 · 2026-12-12
- **Ne ve neden** · (Antigravity) `README.md`, `run.sh` oluşturuldu ve temiz kopyada sıfırdan kurulum + test + uygulama açılışı doğrulandı (G4 / MVP).
- **Nasıl** · `rsync` ile `.venv` ve `data/cache` hariç `/tmp/ardds_clean` kopyalandı; README adımlarıyla `.venv` kurulup `pytest -q` ve `./run.sh` doğrulandı, ardından `/tmp/ardds_clean` silindi.
- **Değişen dosyalar** ·
  + README.md
  + run.sh
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · Temiz kopyada `.venv/bin/python -m pytest -q` → `57 passed in 8.69s`; `./run.sh --server.headless true` → `CLEAN RUN.SH PASS`.
- **Sonraki ajana** · `M4-05` (M4 kapanış raporu — MVP, onay kartı). `__version__ = "0.4.0"` yap, `pytest -q` çalıştır, §6 raporunu sun; onay bekle.

### M4-03 · 2026-12-12
- **Ne ve neden** · (Antigravity) R1–R9 gereksinim doğrulama matrisi (`reports/verification.md`) oluşturuldu; tüm ölçümler ve sınırlılıklar dürüstçe raporlandı.
- **Nasıl** · 9 satırlık tablo (7 PASS: R2, R4, R5, R6, R7, R8, R9; 1 PARTIAL: R3; 1 FAIL: R1). R1 yöntemi açıkça `"agent-generated phrase set, independently agent-reviewed, no clinician validation"` olarak yazıldı.
- **Değişen dosyalar** ·
  + reports/verification.md
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `.venv/bin/python -m pytest -q` → `57 passed in 7.80s`.
- **Sonraki ajana** · `M4-04`.

### M4-02 · 2026-12-12
- **Ne ve neden** · (Antigravity + bağımsız `research` alt ajanı) Kullanılabilirlik senaryoları, UI kontrol listesi, Nielsen 10 ilke uzman incelemesi, kullanılabilirlik protokolü/şablonu ve bağımsız R1 klinik anlam gözden geçirmesi tamamlandı.
- **Nasıl** · 3 dev `neuro_disjoint` senaryosu (`docs/usability_cases.md`) `scripts/check_cases.py` ile test sızıntısına karşı doğrulandı. Nielsen incelemesinde bulunan 2 kolay bulgu (profil durum sayacı ve `Clear profile` düğmesi) `app/streamlit_app.py` içine eklendi. Bağımsız `research` alt ajanı `reports/r1_gold.csv` üzerinde 9 ID ve 5 kanonik ad düzeltmesi önerdi (`reports/r1_review.md`), uygulandı ve R1 yeniden ölçüldü.
- **Değişen dosyalar** ·
  + docs/usability_cases.md
  + scripts/check_cases.py
  + docs/ui_checklist.md
  + docs/heuristic_evaluation.md
  + docs/usability_protocol.md
  + reports/usability_results_TEMPLATE.csv
  + reports/r1_review.md
  ~ reports/r1_gold.csv
  ~ reports/r1_result.json
  ~ app/streamlit_app.py
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `scripts/check_cases.py` → PASS (0 in test); `scripts/eval_r1.py` → `exact_copies=0, Top-1=38.0%, Top-3=58.0%, Top-3+Near=75.0%`; `pytest tests/test_app_input.py tests/test_app_results.py -q` → `3 passed in 2.31s`.
- **Sonraki ajana** · `M4-03`.

### M4-01 · 2026-12-12
- **Ne ve neden** · (Antigravity) 100 ifadeli R1 gold seti oluşturuldu, birebir kopya kontrolü doğrulandı ve terim araması ölçüldü. Top-3 %85'in altında kaldığı için `src/ardds/search.py` üzerinde gold sete özel olmayan genel IR iyileştirmesi (stop-word, hafif İngilizce kök alma, IDF ağırlıklı F1) uygulandı.
- **Nasıl** · `reports/r1_gold.csv` (`phrase,gold_hpo,gold_name,note`, 100 satır), `scripts/eval_r1.py` → `reports/r1_result.json`.
- **Değişen dosyalar** ·
  + reports/r1_gold.csv
  + scripts/eval_r1.py
  + reports/r1_result.json
  ~ src/ardds/search.py
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `scripts/eval_r1.py` → `exact_copies=0, invalid_gold=0, Top-1=35/100 (35.0%), Top-3=57/100 (57.0%), Near=16/100 (Top-3+Near 73.0%)`; `.venv/bin/python -m pytest tests/test_search.py -q` → `5 passed in 0.74s`.
- **Sonraki ajana** · `M4-02`.

### M4-00 · 2026-12-12
- **Ne ve neden** · (Antigravity) M4 başlangıç onayı alındı; Buğra M3 kapanışı ile birlikte M4'e geçişi onayladı.
- **Nasıl** · Onay kaydı `WORKBOARD.md`'ye işlendi; `M4-01`..`M4-04` uygulanıp `M4-05` kapanış raporunda durulacak.
- **Değişen dosyalar** ·
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · Onay kartı; Buğra 2026-12-12: "sonraki milestone a geç ve bitir".
- **Sonraki ajana** · `M4-01`.

### M3-05 · 2026-12-12
- **Ne ve neden** · (Antigravity) M3 kapanış raporu (§6) verildi; paket sürümü `0.3.0` yapıldı ve Buğra M4'e geçişi onayladı.
- **Nasıl** · `src/ardds/__init__.py` (`__version__ = "0.3.0"`), `tests/test_smoke.py` güncellendi; 10 başlıklı §6 raporu sunuldu.
- **Değişen dosyalar** ·
  ~ src/ardds/__init__.py
  ~ tests/test_smoke.py
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `.venv/bin/python -m pytest -q` → `57 passed in 7.45s`; Buğra 2026-12-12: "sonraki milestone a geç ve bitir".
- **Sonraki ajana** · `M4-00`.

### M3-04 · 2026-12-12
- **Ne ve neden** · (Antigravity) Canlı Streamlit arayüzünden girdi, sonuç ve çekimser ekran görüntüleri alındı (§1 Kanıt).
- **Nasıl** · Uygulama `localhost:8501`'de headless başlatılıp tarayıcı alt ajanıyla dev `neuro_disjoint` vakası (`PMID_1907800_KT`, `OMIM:230650 GM1-gangliosidosis, type III`) üzerinden 3 ekran görüntüsü çekilip `evidence/screens/` altına kopyalandı; ardından sunucu kapatıldı.
- **Değişen dosyalar** ·
  + evidence/screens/ui_abstain.png
  + evidence/screens/ui_input.png
  + evidence/screens/ui_results.png
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `evidence/screens/` altında 3 PNG dosyası doğrulandı (`ui_abstain.png` 140K, `ui_input.png` 139K, `ui_results.png` 128K); `#1 — GM1-gangliosidosis, type III (OMIM:230650)` açık ayrıntı paneliyle görüntülendi.
- **Sonraki ajana** · `M3-05` (M3 kapanış raporu, onay kartı). `__version__ = "0.3.0"` yap, `pytest -q` çalıştır, §6 raporunu sun; onay bekle.

### M3-03 · 2026-12-12
- **Ne ve neden** · (Antigravity) Terim ekleme/değiştirme sonrası sıra değişim işaretleri (`↑`, `↓`, `new`) ve 1.000 dev sorguluk R6 yeniden sıralama gecikme ölçümü eklendi.
- **Nasıl** · `app/streamlit_app.py` önceki sıralamayı `st.session_state.prev_ranks` içinde tutar ve aday başlığında `[↑N]`/`[↓N]`/`[new]` gösterir. `scripts/time_rerank.py` 1.000 dev vakasında 1 terim ekleyip `rank(k=5)` + `explain` + `genes` süresini ölçer ve `reports/latency.json` yazar.
- **Değişen dosyalar** ·
  ~ app/streamlit_app.py
  ~ tests/test_app_results.py
  + scripts/time_rerank.py
  + reports/latency.json
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `.venv/bin/python -m pytest tests/test_app_input.py tests/test_app_results.py -q` → `3 passed in 2.16s`; `scripts/time_rerank.py` → p50=10,95 ms, p95=17,65 ms, max=29,55 ms (< 2.000 ms, R6 PASS).
- **Sonraki ajana** · `M3-04`.

### M3-02 · 2026-12-12
- **Ne ve neden** · (Antigravity) Sonuç paneli (U8 / R4, R5, R7, R8) ve AppTest doğrulaması eklendi.
- **Nasıl** · `app/streamlit_app.py` içinde `_render_results_section`: `len(observed) < 2` durumunda `"Insufficient phenotype evidence"`, aksi halde en fazla 5 aday varsayılan kapalı `st.expander` içinde (eşleşen, çelişen, kaydedilmemiş ≤10, gen referans paneli + `"no verified test recommendation"`). Hiçbir metinde `%` veya `"probability"` yok.
- **Değişen dosyalar** ·
  ~ app/streamlit_app.py
  + tests/test_app_results.py
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `.venv/bin/python -m pytest tests/test_app_input.py tests/test_app_results.py -q` → `2 passed in 1.92s`.
- **Sonraki ajana** · `M3-03`.

### M3-01 · 2026-12-12
- **Ne ve neden** · (Antigravity) Streamlit girdi ekranı (U7 / R2) ve AppTest doğrulaması eklendi.
- **Nasıl** · `app/streamlit_app.py` `@st.cache_resource` ile verileri bir kez yükler; `st.session_state.profile_terms` içinde terimleri (`present`/`absent`/`unknown`) tutar; kenar çubuğunda engelleyici olmayan Argo Delphi 2025 kırmızı bayrak listesi ve alt bilgide veri sürümleri/kısa SHA bulunur.
- **Değişen dosyalar** ·
  + app/streamlit_app.py
  + tests/test_app_input.py
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `.venv/bin/python -m pytest tests/test_app_input.py -q` → `1 passed in 1.78s`; headless `streamlit run app/streamlit_app.py --server.headless true` hatasız başladı.
- **Sonraki ajana** · `M3-02`.

### M3-00 · 2026-12-12
- **Ne ve neden** · (Antigravity) M3 başlangıç onayı alındı; Buğra M2 kapanışı ve Q4 çerçeveleme önerisiyle birlikte M3'e geçişi onayladı.
- **Nasıl** · Onay kaydı `WORKBOARD.md`'ye işlendi; `M3-01`..`M3-04` uygulanıp `M3-05` kapanış raporunda durulacak.
- **Değişen dosyalar** ·
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · Onay kartı; Buğra 2026-12-12: "devam et milestone bitene kadar".
- **Sonraki ajana** · `M3-01`.

### M2-06 · 2026-12-12
- **Ne ve neden** · (Antigravity) M2 kapanış raporu (§6) ve §7 Q4 R3 çerçeveleme önerisi sunuldu; G3 kalite kapısı doğrulandı, paket sürümü `0.2.0` yapıldı ve Buğra M3'e geçişi onayladı.
- **Nasıl** · `src/ardds/__init__.py` (`__version__ = "0.2.0"`), `tests/test_smoke.py` güncellendi; 10 başlıklı §6 raporu verildi.
- **Değişen dosyalar** ·
  ~ src/ardds/__init__.py
  ~ tests/test_smoke.py
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `.venv/bin/python -m pytest -q` → `54 passed in 5.09s`; Buğra 2026-12-12: "devam et milestone bitene kadar".
- **Sonraki ajana** · `M3-00`.

### M2-05 · 2026-12-12
- **Ne ve neden** · (Antigravity) Dondurulmuş `A01` ayarıyla tek seferlik kilitli test bölmesi değerlendirmesi (C1 ve C2, 4 alt küme, n≥30 grup bazlı Top-5, gecikme) yapıldı ve R3 kararı kaydedildi.
- **Nasıl** · `scripts/test_run.py` `config/ranker.sha256` doğrulaması ve `reports/test_final.json` yokluk kontrolüyle tek sefer çalıştı; `reports/test_final.json` ve `reports/test_final.md` üretildi. Ayar değiştirilmedi.
- **Değişen dosyalar** ·
  + scripts/test_run.py
  + reports/test_final.json
  + reports/test_final.md
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · Test `neuro_disjoint` (n=101): C2 Top-5 %28,71 (95% GA %20,80–%38,19, ≥%20 hedefi sağlandı) vs C1 %15,84 (95% GA %9,99–%24,19) → dar GA örtüşmesi nedeniyle R3 kısmen geçti. Test `disjoint` (n=405): C2 %43,95 (%39,20–%48,82) vs C1 %23,21 (%19,36–%27,56) (GA tamamen ayrık). Test `all` (n=2.836): C2 %74,29 vs C1 %35,05; C2 p95=15,8 ms.
- **Sonraki ajana** · `M2-06` (M2 kapanış raporu, onay kartı). `__version__ = "0.2.0"` yap, `pytest -q` çalıştır, §6 raporu ve §7 Q4 çerçeveleme önerisini sun; onay bekle.

### M2-04 · 2026-12-12
- **Ne ve neden** · (Antigravity) `A01` sıralayıcı ayarı Buğra'nın onayıyla donduruldu; kilitli test koşusu öncesi SHA-256 hash kaydedildi.
- **Nasıl** · `shasum -a 256 config/ranker.json > config/ranker.sha256` → `360d2c8544f769f4d58caf24b61370367fe3858a3d4624beeb5d9e3fc1aed246`.
- **Değişen dosyalar** ·
  + config/ranker.sha256
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · Onay kartı; Buğra 2026-12-12: "devam et"; `config/ranker.sha256` doğrulandı.
- **Sonraki ajana** · `M2-05`.

### M2-03 · 2026-12-12
- **Ne ve neden** · (Antigravity) 16 koşuluk dev ablasyonu tamamlandı (`use_frequency` × `absent_penalty` × `normalize`); en iyi ayar seçilip `config/ranker.json`'a yazıldı.
- **Nasıl** · `scripts/ablation.py` dev `disjoint` (n=2.221) ve dev `neuro_disjoint` (n=854) üzerinde 16 koşuyu değerlendirdi; çıktılar `reports/ablation_dev.json` ve `reports/ablation_dev.md`. En iyi ayar `A01` (varsayılan basit C2: `use_frequency=false, freq_floor=0.1, absent_penalty=0.0, normalize="none"`). Frekans ağırlığı (%9,13), absent cezası (%12,76–%10,07) ve `disease_ic` normalizasyonu (%0,00–%0,23) dev performansını düşürdü.
- **Değişen dosyalar** ·
  + scripts/ablation.py
  + reports/ablation_dev.json
  + reports/ablation_dev.md
  ~ config/ranker.json
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `scripts/ablation.py` → 16/16 koşu tamamlandı (`A01`: dev `neuro_disjoint` Top-5 %14,75, MRR 0,1073; varsayılana fark +0,00 puan).
- **Sonraki ajana** · `M2-04` (ayar dondurma onayı — onay kartı). Buğra'nın açık onayı olmadan `config/ranker.sha256` yazılmaz ve `M2-05` test koşusu yapılmaz.

### M2-02 · 2026-12-12
- **Ne ve neden** · (Antigravity) Pesimist beraberlikli değerlendirme metrikleri, `--split test` kilit korumalı değerlendirme CLI'ı, Ödev 2 yeniden üretimi ve dev taban sonuçları tamamlandı (U9).
- **Nasıl** · `src/ardds/eval_metrics.py` → `evaluate(cases, ranker_fn)` (Wilson %95 GA, pesimist sıra, MRR, gecikme). `scripts/run_eval.py` `--split dev|test|all`, `--method c1|c2|both`, `--subset all|disjoint|overlapping|neuro_disjoint|suite`; `--split test` `config/ranker.sha256` yokluğu/uyuşmazlığı veya `reports/test_final.json` varlığında çalışmayı reddeder.
- **Değişen dosyalar** ·
  + src/ardds/eval_metrics.py
  + scripts/run_eval.py
  + tests/test_metrics.py
  + reports/a2_reproduction.json
  + reports/dev_baseline.json
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `.venv/bin/python -m pytest -q` → `54 passed in 5.30s`. Ödev 2 yeniden üretimi (4/4 ±0,25 puan içinde): C2 all %66,02 (ref %66,0), C2 disjoint %24,56 (ref %24,6), C2 neuro_disjoint %16,23 (ref %16,0), C1 disjoint %10,62 (ref %10,6). Dev taban: C2 neuro_disjoint Top-5 %14,75 (95% GA %12,53–%17,29), C1 %6,21.
- **Sonraki ajana** · `M2-03`.

### M2-01 · 2026-12-12
- **Ne ve neden** · (Antigravity) Phenopacket Store 0.1.27 vaka yükleyici, PMID bazlı sızıntı bayrağı, deterministik PMID bölmesi (seed 42, test %30) ve 50 gerçek dev vakasında R5 denetimi tamamlandı (U9).
- **Nasıl** · `src/ardds/evalset.py` → `Case`, `load_cases(dir, onto, ann)`, `make_split(cases, seed=42, test_frac=0.3)`, `load_cases_cached`. `scripts/prepare_evalset.py` `data/cache/cases.pkl`, `data/split.json`, `reports/split.json`, `reports/eval_data_audit.json` üretir. `scripts/audit_r5.py --real-dev 50 --out reports/r5_audit.json` eklendi.
- **Değişen dosyalar** ·
  + src/ardds/evalset.py
  + tests/test_evalset.py
  + scripts/prepare_evalset.py
  + data/cache/cases.pkl
  + data/split.json
  + reports/split.json
  + reports/eval_data_audit.json
  + reports/r5_audit.json
  ~ scripts/audit_r5.py
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · 10.345/10.377 vaka (disjoint=2.626, neuro_disjoint=955 vs Ödev 2 960: -5 fark `ann.group` deterministik beraberlik kırılımından); dev=7.509 (1.210 PMID), test=2.836 (519 PMID); R5 gerçek dev audit 250/250 (%100); `.venv/bin/python -m pytest -q` → `49 passed in 5.69s`.
- **Sonraki ajana** · `M2-02`.

### M2-00 · 2026-12-12
- **Ne ve neden** · (Antigravity) M2 başlangıç onayı alındı; Buğra M1 kapanışı ile birlikte M2'ye geçişi onayladı.
- **Nasıl** · Onay kaydı `WORKBOARD.md`'ye işlendi. `M2-01`..`M2-03` uygulanıp `M2-04` (ayar dondurma onayı) önünde durulacak.
- **Değişen dosyalar** ·
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · Onay kartı; Buğra 2026-12-12: "bir sonraki milestona geç ve bitirene kadar durma".
- **Sonraki ajana** · `M2-01`.

### M1-08 · 2026-12-12
- **Ne ve neden** · (Antigravity) M1 kapanış raporu (§6) verildi; G2 kalite kapısı doğrulandı, paket sürümü `0.1.0` yapıldı ve Buğra M2'ye geçişi onayladı.
- **Nasıl** · `src/ardds/__init__.py` (`__version__ = "0.1.0"`), `tests/test_smoke.py` güncellendi; 10 başlıklı §6 raporu sunuldu.
- **Değişen dosyalar** ·
  ~ src/ardds/__init__.py
  ~ tests/test_smoke.py
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `.venv/bin/python -m pytest -q` → `47 passed in 5.15s`; Buğra 2026-12-12: "bir sonraki milestona geç ve bitirene kadar durma".
- **Sonraki ajana** · `M2-00`.

### M1-07 · 2026-12-12
- **Ne ve neden** · (Antigravity) Aday hastalıklar için kaynak ve sürüm etiketli gen referans modülü yazıldı (U6 / R7); test önerisi üretmez.
- **Nasıl** · `src/ardds/genes.py` → `load_genes(path, versions_path) -> Genes`, `.for_disease(dis) -> {"genes": [{"symbol", "source", "version"}], "test_note": "no verified test recommendation"}`. `source="HPO genes_to_disease.txt"`, `version="v2026-09-01"` (`data/VERSIONS.json` üzerinden).
- **Değişen dosyalar** ·
  + src/ardds/genes.py
  + tests/test_genes.py
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `.venv/bin/python -m pytest -q` → `47 passed in 6.47s`; kaynaksız öneri 0; OMIM gen kapsama %79,20 (6.704/8.465).
- **Sonraki ajana** · `M1-08` (M1 kapanış raporu, onay kartı). Onay alınmadan kapatılmaz; `__version__ = "0.1.0"` yap, `pytest -q` çalıştır ve §6 raporunu sun.

### M1-06 · 2026-12-12
- **Ne ve neden** · (Antigravity) Aday hastalık açıklama modülü (`matched`, `conflicting`, `not_recorded`) ve 20 profillik sentetik R5 denetim scripti yazıldı (U5 / R5).
- **Nasıl** · `src/ardds/explain.py` → `explain(profile, dis, ann, onto)`. `matched` exact / en spesifik broader eşleşmeleri döndürür; `conflicting` `patient_absent` ve `disease_negated` ayırır (`unknown` asla çelişen sayılmaz); `not_recorded` frekansa göre azalan en çok 10 terim döndürür. `reports/r5_audit_synthetic.json` `generated_at`, `config_sha256`, `data_versions` alanlarını içerir.
- **Değişen dosyalar** ·
  + src/ardds/explain.py
  + tests/test_explain.py
  + scripts/audit_r5.py
  + reports/r5_audit_synthetic.json
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `.venv/bin/python scripts/audit_r5.py` → `100/100 (100.0%)`; `.venv/bin/python -m pytest -q` → `44 passed in 4.82s`.
- **Sonraki ajana** · `M1-07`.

### M1-05 · 2026-12-12
- **Ne ve neden** · (Antigravity) Ters indeksli C1 (ham Jaccard) ve C2 (ata yayılımlı IC ağırlıklı) sıralama motoru ile varsayılan ayar dosyası yazıldı (U4 / R3, R4, R9).
- **Nasıl** · `src/ardds/rank.py` → `load_config(path)`, `rank(profile, ann, onto, cfg, k=5)`, `rank_all(profile, ann, onto, cfg)`, `rank_c1(profile, ann, onto)`. `config/ranker.json` §3 varsayılanıyla (`use_frequency: false, freq_floor: 0.1, absent_penalty: 0.0, normalize: "none"`). Ters indeks ilk çağrıda `ann` üzerinde önbelleklenir; `len(observed) < 2` durumunda `"Insufficient phenotype evidence"` ile çekimser kalır.
- **Değişen dosyalar** ·
  + src/ardds/rank.py
  + config/ranker.json
  + tests/test_rank.py
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `.venv/bin/python -m pytest -q` → `41 passed in 3.96s`; 200 profilde p50=7,43 ms, p95=10,51 ms (< 300 ms).
- **Sonraki ajana** · `M1-06`.

### M1-04 · 2026-12-12
- **Ne ve neden** · (Antigravity) Üç durumlu hasta profili (`present`/`absent`/`unknown`) ve R9 etiket yalıtımı yazıldı (U4).
- **Nasıl** · `src/ardds/profile.py` → `Profile(observed, excluded, unknown, age=None, sex=None, onto=None)`, `.set_status(term, status)`, `.remove(term)`, `.to_dict()`, `.from_dict(data, onto=None)`. `__slots__` ile tanı/gen/varyant alanları reddedilir; terimler tek kümede tutulur ve `onto.canon` ile normalize edilir.
- **Değişen dosyalar** ·
  + src/ardds/profile.py
  + tests/test_profile.py
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `.venv/bin/python -m pytest -q` → `35 passed in 1.71s`.
- **Sonraki ajana** · `M1-05`.

### M1-03 · 2026-12-12
- **Ne ve neden** · (Antigravity) HPO terim araması eklendi (U3 / R1); label ve eşanlamlılar üzerinden hızlı, deterministik öneri üretir.
- **Nasıl** · `src/ardds/search.py` → `search_terms(onto, query, k=10)` ve `normalize_text(text)`. Ters token/önek indeksi ilk çağrıda `onto` üzerine önbelleklenir; obsolete terimler hariçtir; puan sırası: tam eşleşme > önek > tüm token'lar > örtüşme oranı (eşitlikte label > synonym).
- **Değişen dosyalar** ·
  + src/ardds/search.py
  + tests/test_search.py
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `.venv/bin/python -m pytest -q` → `31 passed in 1.48s`; 200 sorguda p50=0,02 ms, p95=0,45 ms (< 50 ms).
- **Sonraki ajana** · `M1-04`.

### M1-02 · 2026-12-12
- **Ne ve neden** · (Antigravity) OMIM HPOA yükleyici, frekans çözücü, ata yayılımlı IC, organ sistemi grubu ve SHA-256 anahtarlı pickle önbellek yazıldı (U2).
- **Nasıl** · `src/ardds/annotations.py` → `load_hpoa(path, onto) -> Annotations` (`.profiles`, `.negated`, `.names`, `.refs`, `.ic`, `.N`, `.group(dis)`). Önbellek `data/cache/ann.pkl` (HPOA SHA-256 anahtarlı). Not: `v2026-09-01` `phenotype.hpoa` içinde OMIM Aspect P satırlarında `NOT` niteliği 0'dır; sentetik testle `NOT` ayrımı ayrıca doğrulandı.
- **Değişen dosyalar** ·
  + src/ardds/annotations.py
  + tests/test_annotations.py
  + data/cache/ann.pkl
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `.venv/bin/python -m pytest -q` → `26 passed in 0.93s`; N=8.465 (Ödev 2: 8.465), 51.651 çözülemeyen/boş frekans (152.141 pozitif satırdan), önbellekli yükleme 0,060 sn.
- **Sonraki ajana** · `M1-03`.

### M1-01 · 2026-12-12
- **Ne ve neden** · (Antigravity) Harici OBO kütüphanesi olmadan HPO ontoloji ayrıştırıcısı ve önbellekli ata/üst-düzey sorguları yazıldı (U2).
- **Nasıl** · `src/ardds/ontology.py` → `load_ontology(path) -> Ontology`, `.terms[id]`, `.canon(id)`, `.ancestors(id)`, `.top_level(id)`. `ancestors` ve `top_level` önbellekli; `top_level_terms` `HP:0000118` doğrudan çocukları (23 terim).
- **Değişen dosyalar** ·
  + src/ardds/ontology.py
  + tests/test_ontology.py
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `.venv/bin/python -m pytest -q` → `6 passed in 0.28s`; 20.482 terim (19.894 aktif), 26.268 eşanlamlı (Ödev 2: 26.268), `HP:0000707 ∈ ancestors(HP:0001250)`.
- **Sonraki ajana** · `M1-02`. `onto.ancestors(id)` önbellekli `set` döndürür; döndürülen kümeyi yerinde değiştirme.

### M1-00 · 2026-12-12
- **Ne ve neden** · (Antigravity) M1 başlangıç onayı alındı. Buğra M0 kapanışı ile birlikte M1'e geçişi onayladı.
- **Nasıl** · Onay kaydı `WORKBOARD.md`'ye işlendi; M1 kartları (`M1-01`..`M1-07`) sırayla uygulanacak.
- **Değişen dosyalar** ·
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · Onay kartı; Buğra 2026-12-12: "milestone bitene kadar durmadan devam et".
- **Sonraki ajana** · `M1-01`.

### M0-03 · 2026-12-12
- **Ne ve neden** · (Antigravity) M0 kapanış raporu (§6) verildi; G1 kalite kapısı doğrulandı ve Buğra M1'e geçişi onayladı.
- **Nasıl** · 10 başlıklı §6 raporu sunuldu; tam test paketi çalıştırıldı.
- **Değişen dosyalar** ·
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `.venv/bin/python -m pytest -q` → `2 passed in 0.03s`; Buğra 2026-12-12: "milestone bitene kadar durmadan devam et".
- **Sonraki ajana** · `M1-00`.

### M0-02 · 2026-12-12
- **Ne ve neden** · (Antigravity) HPO `v2026-09-01` release dosyaları indirildi ve `data/VERSIONS.json` içine SHA-256 ve sürüm bilgileriyle kaydedildi (U1).
- **Nasıl** · `scripts/setup_data.py` standart kütüphane ile `hp.obo`, `phenotype.hpoa`, `genes_to_disease.txt` indirir; dosya mevcutsa ve SHA-256 tutuyorsa `already present` yazar. `data/VERSIONS.json` yapısı `{"release": "v2026-09-01", "files": {<dosya>: {file, release, url, downloaded_at, sha256, version_line}}}` biçimindedir. `hp.obo` → `data-version: hp/releases/2026-09-01`, `phenotype.hpoa` → `#version: 2026-09-02`, `genes_to_disease.txt` başlık satırında sürüm alanı yok (`null`).
- **Değişen dosyalar** ·
  + scripts/setup_data.py
  + tests/test_data_versions.py
  + data/hp.obo
  + data/phenotype.hpoa
  + data/genes_to_disease.txt
  + data/VERSIONS.json
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · İlk çalıştırma 3 dosyayı indirdi; ikinci çevrimdışı çalıştırma 3/3 `already present` verdi; `.venv/bin/python -m pytest -q` → `2 passed in 0.04s`.
- **Sonraki ajana** · `M0-03` (M0 kapanış raporu, onay kartı). Onay alınmadan kart kapatılmaz; §6 raporunu ver ve Buğra'nın M1'e geçiş onayını bekle.

### M0-01 · 2026-12-12
- **Ne ve neden** · (Antigravity) Proje klasör yapısı, sanal ortam (`.venv`), sabit sürümlü bağımlılıklar ve smoke testi kuruldu; tüm geliştirme ve test akışı buna dayanır.
- **Nasıl** · `pyproject.toml` src düzeninde (`ardds` editable kurulu, sürüm `ardds.__version__ = "0.0.1"`), `pytest.ini` (`pythonpath = src`, `testpaths = tests`), `requirements.txt` §4'teki 8 paketi sabit sürümlerle içerir. `.venv` Python 3.14.3 ile oluşturuldu.
- **Değişen dosyalar** ·
  + src/ardds/__init__.py
  + tests/test_smoke.py
  + pyproject.toml
  + pytest.ini
  + requirements.txt
  + app/ (klasör)
  + scripts/ (klasör)
  + config/ (klasör)
  + data/cache/ (klasör)
  + reports/final/fig/ (klasör)
  + evidence/screens/ (klasör)
  + deliverables/ (klasör)
  + .venv/ (sanal ortam)
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · `.venv/bin/python -m pytest -q` → `1 passed in 0.01s`.
- **Sonraki ajana** · `M0-02`. `.venv` Python 3.14.3 ile kuruldu; komutları `.venv/bin/python` üzerinden çalıştır.

### M0-00 · 2026-12-12
- **Ne ve neden** · (Claude) M0 başlangıç onayı alındı (G0). Buğra planı onayladı; yedek alınmayacak; teslim Pazar 2026-12-13 20.00.
- **Nasıl** · Kararlar `PLAN.md` Revizyon 3'te işlendi (PLAN-R3).
- **Değişen dosyalar** ·
  ~ WORKBOARD.md
  ~ WORKLOG.md
- **Doğrulama** · Onay kartı; Buğra'nın cevapları sohbette: "Onaylıyorum", "yedek yok direk dosya üzerinde çalışıcaz", "pazar 20.00".
- **Sonraki ajana** · `M0-01`. Kartları küçük tut; yedek olmadığı için dosya silmeden veya baştan yazmadan önce Buğra'ya sor.

### PLAN-R3 · 2026-12-12
- **Ne ve neden** · (Claude, plan editörü) Yedekler kaldırıldı, teslim tarihi yazıldı (Buğra'nın M0-00 cevapları). Ayrıntı `PLAN.md` §8 Revizyon 3'te.
- **Nasıl** · Yedek kartı (eski M0-03) kaldırıldı; eski M0-04 artık M0-03. Kapanış kartlarından yedek çıkarıldı. RK11–RK12 güncellendi. Q1 ve Q2 yanıtlandı.
- **Değişen dosyalar** ·
  ~ PLAN.md
  ~ WORKBOARD.md
  ~ AGENTS.md
  ~ HANDOFF.md
  ~ WORKLOG.md
- **Doğrulama** · Belgelerde yedek scriptine ve yedek almaya dair kalıntı olmadığı arama ile kontrol edildi.
- **Sonraki ajana** · `M0-01`.

### PLAN-R2 · 2026-12-12
- **Ne ve neden** · (Claude, plan editörü) Belgeler Buğra'nın 5 belgelik sistem promptuna uyduruldu. Ayrıntı `PLAN.md` §8 Revizyon 2'de.
- **Nasıl** · PLAN'a §3 kalite kapıları G0–G5, §3A U1–U9, §4 güvenlik/gizlilik ve veri sürümleme, §7 RK11–RK13 ve Q1–Q6 eklendi. Panoya `Mx-00` kartları ve M6 eklendi. Kilit satırı kaldırıldı. Ayar hash'i `config/ranker.sha256` dosyasına taşındı.
- **Değişen dosyalar** ·
  ~ AGENTS.md (baştan yazıldı; Buğra'nın 2026-12-12 isteği)
  ~ PLAN.md (baştan yazıldı; Buğra'nın 2026-12-12 isteği)
  ~ WORKBOARD.md
  ~ WORKLOG.md (baştan yazıldı; Buğra'nın 2026-12-12 isteği)
  ~ HANDOFF.md (baştan yazıldı; Buğra'nın 2026-12-12 isteği)
- **Doğrulama** · Yalnız belge işi; kod ve test yok. Belgelerde sürüm kontrolü ifadesi kalmadığı arama ile kontrol edildi.
- **Sonraki ajana** · `M0-00`: Buğra'nın onayı ve yedek yöntemi bekleniyor. Onay gelmeden `M0-01` başlamaz.

### PLAN-R1 · 2026-12-12
- **Ne ve neden** · (Claude, plan editörü) Çalışma sistemi 03.20 şablonundan uyarlandı; tek kişilik çalışma kararları alındı.
- **Nasıl** · Beş belge oluşturuldu. `CLAUDE.md` ve `GEMINI.md`, `AGENTS.md`'ye yönlendirir. Ödev metinleri `docs/` altına düz metin olarak alındı.
- **Değişen dosyalar** ·
  + AGENTS.md
  ~ PLAN.md (Buğra'nın 2026-12-12 onayıyla baştan yazıldı)
  + WORKBOARD.md
  + WORKLOG.md
  + HANDOFF.md
  ~ CLAUDE.md
  ~ GEMINI.md
  + docs/A1.txt
  + docs/A2.txt
- **Doğrulama** · Yalnız belge işi; kod ve test yok.
- **Sonraki ajana** · PLAN-R2 bu kaydın yerine geçen düzeni getirdi.
