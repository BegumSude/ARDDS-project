# ARDDS · Ajan devir notu

Bu not, projeye katılan her geliştirme ajanı (Claude, Antigravity veya başkası) ve her yeni oturum içindir.

## Başlarken okuma sırası

1. `AGENTS.md`: yetki, kapsam, geri alınamaz işlem ve teslim kuralları.
2. `PLAN.md` §8 **Değişiklik kaydı**. Son revizyon: **Revizyon 6 · 2026-12-13**.
3. Bu dosyadaki "Revizyon N'nin koda etkisi" bölümleri, en yeniden başlayarak.
4. `WORKBOARD.md` başındaki **Sıradaki görev**, o kartın satırı ve kart notu.
5. Gerekirse `WORKLOG.md` içinde yalnız ilgili kartın kaydı.

`PLAN.md`'nin tamamını her seferinde okuma. Kartın **Oku** hücresindeki bölümler yeterlidir.

## Roller ve yetkileri

- **Sahip (Buğra):** ürün kararları; her `Mx-00` ve kapanış onayı; `M2-04` ayar dondurma ve `M5-05` final taslak onayı; yazar bilgisi; teslim kararı.
- **Plan editörü (Claude, Buğra'nın 2026-12-12 yetkisi):** `PLAN.md`, `WORKBOARD.md` kart tanımları, `AGENTS.md` ve bu dosyayı yalnız Buğra'nın kararına göre değiştirir. Her plan değişikliğinde dört iş yapar:
  1. `PLAN.md` §8 kaydı,
  2. bu dosyaya koda etkisi özeti,
  3. etkilenen kartların güncellenmesi,
  4. `WORKLOG.md`'ye `PLAN-RN` kaydı.

  Kart da uygulayabilir; o zaman geliştirme ajanı kurallarına uyar.
- **Geliştirme ajanı (Claude, Antigravity veya başkası):** kartları sırayla, tek tek uygular. Planı, kart tanımını, sırayı ve kabul koşulunu değiştirmez. Çelişki görürse durur ve sorar.

## Ürün özeti

- **Ne:** ARDDS, hekimin İngilizce yazdığı bulguları HPO terimlerine eşleyen yerel bir Streamlit uygulaması. Her terim present / absent / unknown olarak işaretlenir. C2 yöntemi (IC ağırlıklı, ata yayılımlı eşleştirme) ile bütün OMIM hastalıklarını sıralar. En fazla 5 adayı eşleşen, çelişen ve kaydedilmemiş bulgularla birlikte gösterir.
- **Ne yapmaz:** teşhis koymaz, yüzde veya olasılık göstermez, test önermez. Gen bilgisi yalnız referanstır.
- **Doğrulama:** Phenopacket Store vakalarında, yayın-ayrık (disjoint) ve sinir sistemi odaklı kilitli bir test bölmesiyle yapılır.
- **Kapsam:** Interdisciplinary Design Project final projesi. Gün 1 (Cumartesi 2026-12-12) M0–M2, Gün 2 (Pazar 2026-12-13) M3–M5. **Teslim: Pazar 2026-12-13, 20.00.** M6 teslim sonrasıdır.
- **Kaynaklar:** ürün kuralları `PLAN.md` §2, birimler §3A, mimari §4.

## İlerleme durumu (2026-12-12)

- Son tamamlanan kart: `M5-04` (final rapor taslağı). Ardından `PLAN-R4` (teslim öncesi inceleme düzeltmeleri) ve `PLAN-R5` (arayüz sadeleştirme) işlendi.
- Sıradaki kart: `M5-05` (taslak ve yazar bilgisi onayı, Buğra'dan).
- Son yedek: yok. Yedek alınmaz (PLAN Revizyon 3); her silme, baştan yazma ve toplu değişiklik için Buğra'ya sor.
- Proje kökü: `/Users/bugra/Desktop/interdisciplinary/ARDDS`. Paket `src/ardds/`, arayüz `app/streamlit_app.py`, betikler `scripts/`, sonuçlar `reports/`, rapor bölümleri `reports/final/`. `pytest -q` → 102 passed (2026-12-13, Begüm'ün değişiklikleri alındıktan sonra).

## Revizyon 6'nın koda etkisi (2026-12-13)
- Begüm Sude Bölükbaş'ın arayüz tasarımı alındı (`app/streamlit_app.py`, `app/styles.css`, `.streamlit/config.toml`): numaralı üç panel, kenar çubuğunda hasta bilgileri/örnek vaka/kırmızı bayraklar, aday kartında görünür "Sıralama gerekçesi" ve önizleme. Ayrıntı: `WORKLOG.md` → EXT-BEGUM, PLAN-R6.
- İsteğe bağlı açıklama asistanı: `src/ardds/assistant/`, `app/assistant_panel.py`. `ARDDS_AI_ENABLED` tanımsızken görünmez ve dış istek yapmaz. Anahtar yalnız yerel `.env`'den okunur; `.env` teslim paketine girmez (`M5-08`). Açmadan önce Buğra'ya aylık maliyet sorulur.
- Yerel `.env` Gemini ücretsiz katmanına göre hazır (`gemini-3.5-flash-lite`, OpenAI uyumlu adres), anahtarı Buğra girdi ve bağlantı 2026-12-13'te doğrulandı (`WORKLOG.md` → EXT-LLM). `.env` teslim paketine girmez. Anthropic bağlantısı güncel model kurallarına uyduruldu.
- Testler: `tests/conftest.py` her testte asistanı kapatır ve `.env`'i yok sayar. `tests/test_assistant_app.py` yerel bir sahte sunucu (127.0.0.1) kullanır; gerçek sağlayıcıya istek gitmez.
- Asistan açıkken arayüz üç sütuna geçer; 1440 piksel genişlikte durum düğmeleri sıkışıyor (ör. "Prese nt"). Şekil 2–4 asistan kapalıyken yeniden çekildi (2026-12-13).
- Plan, rapor (`s1_4.md` §4.4 yeni, `s5_6.md`, `s7_11.md`), `reports/verification.md`, kılavuz ve sözlük güncellendi.

## Revizyon 5'in koda etkisi (2026-12-12)

- `app/streamlit_app.py` yeniden düzenlendi: `st.columns([11, 10])` ile solda giriş, sağda sonuç. Ekleme, temizleme, kaldırma ve örnek vaka butonları `on_click` geri çağırmalarıyla çalışır (`_cb_add`, `_cb_clear`, `_cb_load_example`, `_cb_quick_pick`).
- Widget anahtarları: `finding_query`, `add_<HP>` (HPO önerisi), `addc_<HP>` (sık bulgu önerisi), `quick_pick` (sık bulgu listesi), `status_<HP>` (artık `st.radio`, selectbox değil), `remove_<HP>`, `clear_profile`, `load_example`, `toggle_lang`.
- Aday kartları başlığı `#` ile başlayan expander'lardır; testler adayları bu önekle sayar (`tests/test_app_results.py::_candidates`).
- Yeni modül `src/ardds/common_findings.py` (44 bulgu, `fold()`, `match_common()`); test `tests/test_common_findings.py` her kimliği ve İngilizce adı `hp.obo` ile doğrular.
- Değişmeyenler: `ardds.search`, `ardds.rank`, `ardds.explain`, config, değerlendirme sonuçları.

## Revizyon 4'ün koda etkisi (2026-12-12)

- `ardds.rank.rank()` çıktısına `candidates[i]["tied_with"]` ve üst düzeyde `tie_note` eklendi. Sıralama ve metrikler değişmedi.
- `app/streamlit_app.py`: beraberlik uyarısı (`tie_warning`) ve aday başlığında `tie_badge` (EN ve TR metinleri).
- `normalize="disease_ic"` artık `score / sqrt(dis_ic_sum)`. Varsayılan config `none` olduğu için arayüz ve kilitli test etkilenmez.
- `scripts/ablation.py`, `config/ranker.sha256` varsa `config/ranker.json` dosyasına yazmaz.
- Yeni: `scripts/r3_robustness.py` → `reports/r3_robustness.{json,md}`. Test bölmesini skorlamaz; yalnız dev skorlar, test ve tüm veri sayılarını mevcut JSON'lardan okur.
- R3 kararı FAIL. `reports/verification.md` buna göre yazıldı. **Güncel rapor kaynağı (2026-12-13, M5-06c):** hocanın şablonuna göre `reports/final/t0_front.md`, `t1_4.md`, `t5_6.md`, `t7_8.md`, `t9_11.md`, `t_appendix.md`, `references.md` → `scripts/build_report.py` → `Team03_FinalReport.docx/.pdf`. Eski `s*.md` ve `Team03_Final_Report.*` Çöp Kutusu'na taşındı. **R1 (M5-06d):** isteğe bağlı yerel anlamsal arama eklendi (`src/ardds/semantic.py`, `requirements-semantic.txt`, `scripts/setup_embeddings.py`); varsayılan BioLORD-2023, karma Top-3 73.0% (nomic 66.0%), R1 hâlâ FAIL; testler 107.
- Yeni testler: `tests/test_rank.py` (beraberlik, karekök normalizasyonu), `tests/test_app_results.py` (beraberlik uyarısı).

## Revizyon 3'ün koda etkisi (2026-12-12)

- `scripts/backup.sh` yazılmaz. Kapanış kartları yalnız test ve §6 raporundan oluşur.
- M0 artık dört kart: `M0-00` (yapıldı), `M0-01`, `M0-02`, `M0-03` (kapanış).
- Teslim saati sabit: Pazar 20.00. Kesme sırası `PLAN.md` §5'te.

## Revizyon 2'nin koda etkisi (2026-12-12)

- Kod henüz yok. Etkisi, yazılacak koda yöneliktir:
  - **Ayar dondurma:** `scripts/run_eval.py --split test`, `config/ranker.sha256` dosyasını ve `reports/test_final.json` dosyasının yokluğunu kontrol eder (§4 Veri biçimi).
  - **Rapor JSON'ları:** her `reports/*.json` dosyası `generated_at`, `config_sha256` ve `data_versions` alanlarını taşır.
  - **Paket sürümü:** `ardds.__version__` her kapanış kartında artar (M1 → 0.1.0 … M5 → 1.0.0).
- M6 kartları eklendi; teslimden sonra açılır.

## Revizyon 1'in koda etkisi: başlangıç noktaları (2026-12-12)

Bu tespitler 2026-12-12'de yapıldı. Uygulamadan önce doğrula.

- **Vakalar:** `../0.1.27/<GEN>/*.json` (701 gen klasörü, 10.377 JSON). Özet tablo: `../0.1.27/phenopacket_store.summary.tsv` (sütunlar: patient_id, cohort, disease_id, disease, gene, allele_1, allele_2, PMID, filename). Sayım ve süzme için önce bu TSV ucuzdur. Fenotipler yalnız JSON'da.
- **Eski fizibilite prototipi (salt-okunur):** `../ARDDS_feasibility_scripts/`
  - `analyze.py`: grup analizi.
  - `feas.py`: C1/C2 ve gecikme.
  - `feas_g.py`: grup bazlı.
  - `overlap.py`: sızıntı.

  Bu scriptler var olmayan bir `D` klasöründen `hp.obo`, `phenotype.hpoa` ve `all_phenopackets.zip` okur. Yalnız mantık referansıdır; import etme ve kopyalama.
- **Ödev 2 sayıları** (yeniden üretim hedefi): Top-5 değerleri bütün vakalarda %66,0, disjoint %24,6, sinir sistemi disjoint %16,0, C1 disjoint %10,6. Diğer sayılar: N = 8.465; değerlendirilebilir vaka 10.345; disjoint 2.626; sinir sistemi disjoint 960; C2 p95 ≈ 45 ms. Kaynak: `grep -n "Table 7\|Table 8\|Table 9" docs/A2.txt`.
- **Veri:** HPO v2026-09-01 release adresi 2026-12-12'de yanıt verdi (HTTP 302 yönlendirme).
- **Araçlar:** Python 3.12.7. Microsoft Word kurulu (docx2pdf için). python-docx sistemde yok; `.venv` içine kurulacak.

**Bilinen tuzaklar**
- **Test bölmesi:** yalnız `M2-05`'te ve bir kez skorlanır.
- **R3 riski:** Ödev 2'de sinir sistemi disjoint Top-5 %16 ölçüldü, hedef %20. Sonuç ne olursa olsun dürüstçe raporlanır.
- **Absent ve gözlenen:** Phenopacket'lerde 224.863 fenotip girdisinin 132.795'i açıkça "excluded". Bunlar gözlenen sayılmaz. Girilmeyen bulgu absent sayılmaz.
- **Frekans alanı:** HPO terimi, `n/m` kesri, `%` değeri veya boş olabilir.
- **R1 seti:** ifadeler HPO adı veya eşanlamlısının kopyası olamaz. Arama gold sete göre ayarlanmaz.

## Devam etme kuralı

Doğrula → pano → günlük ve değişen dosyalar → dur.

## Yeni ajan oturumuna yapıştırılacak mesaj

"ARDDS çalışma dizini `/Users/bugra/Desktop/interdisciplinary/ARDDS`. `AGENTS.md` kurallarına uy. Önce `PLAN.md` §8 değişiklik kaydını ve `HANDOFF.md`'yi oku. Sonra `WORKBOARD.md` başındaki sıradaki görevi bul; yalnız o kartın satırını, kart notunu ve **Oku** hücresindeki kaynakları oku. Gerekirse `WORKLOG.md`'den yalnız ilgili kaydı aç. Kartı uygula, doğrula, panoyu ve `WORKLOG.md` kaydını değişen dosyaların tam listesiyle güncelle ve dur. Dosya silmeden, bir dosyayı baştan yazmadan veya toplu değişiklik yapmadan önce bana sor. Onay kartını açık onayım olmadan kapatma. Planı değiştirme; çelişki görürsen bana sor."
