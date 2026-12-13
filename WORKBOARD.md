# ARDDS · Ajan görev panosu

**Sıradaki görev** · `M5-05` · Final taslak ve yazar bilgisi onayını al.

**Son plan değişikliği** · `PLAN-R6` (2026-12-13): Begüm'ün arayüz tasarımı ve isteğe bağlı, varsayılanda kapalı açıklama asistanı alındı; 102 test. Önceki: `PLAN-R5` (arayüz sadeleştirme, Türkçe sık bulgu yardımı). Ayrıntı `PLAN.md` §8.

**Son tamamlanan görev** · `M5-04` · Final rapor taslağı tamamlandı (`reports/final/s1_4.md`, `s5_6.md`, `s7_11.md`, 8 şekil, 13/13 kaynak metinde atıflı); `M5-05` onayı ve yazar bilgisi bekleniyor.

## Tek sıra çalışma düzeni

1. **Kartı bul.** Yetki ve teslim kuralları `AGENTS.md` içindedir. Başlıktaki **Sıradaki görev** satırından kart kimliğini al.
   - Kart satırı: `grep -n '^| M1-03 |' WORKBOARD.md`
   - Kart notu: `grep -n -A 14 '^- \*\*M1-03\*\*' WORKBOARD.md`

   Karttaki **Oku** hücresinden başla. Önceki işe bağlıysan `WORKLOG.md` içinden yalnız o kartın kaydını aç. Bir oturumda bir kart.
2. **Onay ve bağımlılıkları kontrol et.** Milestone'un `Mx-00` kartı `Yapıldı` olmadan o milestone'un hiçbir kartı başlamaz. Kartın **Oku** hücresindeki önceki kartlar `Yapıldı` olmalıdır. Onay kartı yalnız Buğra'nın açık onayıyla kapanır; kanıt hücresine tarih ve kararın kendisi yazılır. `Mx-00` kartında Buğra'ya o milestone'un §5 İş/Bitti satırlarını, ilk 3 kartını ve varsa §7'deki açık soruyu kısaca sun.
3. **Doğrula ve ilerlet.** **Bittiğinde** koşulunu komut çalıştırarak doğrula. Durumu `Yapıldı` yap, kanıtı ekle. Üstteki iki satırı güncelle. `WORKLOG.md` en üstüne değişen dosyaların tam listesiyle kayıt ekle. Dur. Kapanış kartında §6 raporunu ver ve onay bekle.
4. **Bloke ve Taşındı.**
   - **Bloke:** İş ilerleyemiyorsa durumu `Bloke` yap; sebebi ve yeniden başlamak için gereken adımı kanıt hücresine yaz. **Sıradaki görev** aynı kartta kalır.
   - **Taşındı:** Plan değişikliğiyle başka karta aktarılan iş `Taşındı` olur; kanıt hücresi yeni kartı gösterir. `Taşındı` yalnız plan editörü tarafından, §8 kaydıyla yapılır.

`§` işaretli referanslar `PLAN.md` bölümleridir; `U1`–`U9` birimleri `PLAN.md` §3A'dadır. Durum değerleri: `Bekliyor`, `Yapıldı`, `Bloke`, `Taşındı`. Ödev metinleri `docs/A1.txt` ve `docs/A2.txt` dosyalarındadır; baştan sona okuma, `grep -n` ile ara. Henüz oluşmamış dosyalar kart notunda tam yoluyla verilmiştir. Modül arayüzü için `PLAN.md` §4 yeterlidir.

---

## M0 · Kurulum (Gün 1)

| Kimlik | İş | Oku | Bittiğinde | Durum | Kanıt |
| --- | --- | --- | --- | --- | --- |
| M0-00 | M0 başlangıç onayını al (G0) | §1, §2, §3, §7 Q1–Q2 | Buğra planı onayladı; Q1 ve Q2 yanıtları §1/§5/§7'ye yazıldı | Yapıldı | Buğra 2026-12-12: "Onaylıyorum"; yedek yok ("direk dosya üzerinde çalışıcaz"); teslim "pazar 20.00" → PLAN Revizyon 3 |
| M0-01 | Proje iskeletini ve sanal ortamı kur | §4, M0-00 | Klasörler, `requirements.txt`, `.venv`, `pyproject.toml`, smoke testi var; `pytest -q` geçer | Yapıldı | Klasörler, `requirements.txt` (8 sabit paket), `.venv` (Python 3.14.3), `pyproject.toml`, `pytest.ini`, `src/ardds/__init__.py`, `tests/test_smoke.py` kuruldu; `.venv/bin/python -m pytest -q` → `1 passed in 0.01s` |
| M0-02 | HPO verisini indir ve sürümleri kaydet | §3 Veri, §3A U1, M0-01 | 3 dosya `data/` altında; `data/VERSIONS.json` hash'leri eşleşiyor; ikinci çalışmada indirmiyor | Yapıldı | `scripts/setup_data.py` ile `v2026-09-01` release'inden 3 dosya indirildi (`hp.obo` 93dace952fcb…, `phenotype.hpoa` e89aa39c8f97…, `genes_to_disease.txt` 7937a1b92779…); `data/VERSIONS.json` yazıldı; ikinci çevrimdışı çalıştırmada 3/3 "already present"; `.venv/bin/python -m pytest -q` → `2 passed in 0.04s` |
| M0-03 | M0 kapanış raporunu ver (§6) | §6, §3 G1 | Tam test paketi geçer; §6 raporu verildi; Buğra M1'e geçişi onayladı | Yapıldı | `.venv/bin/python -m pytest -q` → `2 passed in 0.03s`; §6 raporu verildi; Buğra 2026-12-12: "milestone bitene kadar durmadan devam et" |

**Kart notları**
- **M0-00**
  - Yapıldı (PLAN Revizyon 3).
- **M0-01**
  - Klasörler §4'teki yapıya göre: `src/ardds/`, `tests/`, `app/`, `scripts/`, `config/`, `data/`, `reports/final/fig/`, `evidence/screens/`, `deliverables/`. `docs/` zaten var.
  - `requirements.txt`: §4'teki paketler sabit sürümle (kurulumdan sonra `pip freeze` ile sürümleri yaz).
  - `pyproject.toml` (src layout, `pip install -e .`).
  - `pytest.ini`: `pythonpath = src`, `testpaths = tests`.
  - `src/ardds/__init__.py` (`__version__ = "0.0.1"`), `tests/test_smoke.py`.
- **M0-02**
  - `scripts/setup_data.py`: §3'teki URL'den `hp.obo`, `phenotype.hpoa`, `genes_to_disease.txt` indir.
  - `data/VERSIONS.json` alanları: dosya, URL, indirme zamanı, SHA-256, dosyadaki sürüm satırı (`data-version:` / `#date:` / `#version:`).
  - Dosya varsa ve hash tutuyorsa "already present" yaz.
  - Release'te dosya yoksa en yakın release'i kullan ve farkı kanıta yaz.
- **M0-03**
  - `pytest -q` özet satırı. §6 raporunu ver. Onaya kadar kart `Bekliyor` kalır.
  - Kanıt: test sonucu, onay tarihi ve kararın kendisi.

## M1 · Motor (Gün 1)

| Kimlik | İş | Oku | Bittiğinde | Durum | Kanıt |
| --- | --- | --- | --- | --- | --- |
| M1-00 | M1 başlangıç onayını al | §5 M1, §3A U1–U6, M0-03 | Buğra M1'i açıkça onayladı; tarih ve karar yazıldı | Yapıldı | Buğra 2026-12-12: "milestone bitene kadar durmadan devam et" (M0 kapanışı ve M1 başlangıcı birlikte onaylandı) |
| M1-01 | HPO ontolojisini ayrıştır | §4 `ontology`, `data/hp.obo` | Testler geçer; terim/eşanlamlı sayısı kayıtlı; `HP:0001250` ataları `HP:0000707` içerir | Yapıldı | 20.482 terim (19.894 aktif), 26.268 eşanlamlı (aktif: 26.260), 23 üst düzey sistem, 3.974 alt_id; `HP:0001250` atalarında `HP:0000707` doğrulandı; `.venv/bin/python -m pytest -q` → `6 passed in 0.28s` |
| M1-02 | Anotasyonları, IC'yi, frekansı ve grubu yükle | §3, §4 `annotations` | Testler (frekans tablo testi dahil) geçer; N ve çözülemeyen frekans sayısı kayıtlı; önbellekli yükleme < 5 sn | Yapıldı | N=8.465 (Ödev 2: 8.465), 152.141 pozitif satır, 51.651 çözülemeyen/boş frekans (0,5 yedek), 11.366 IC terimi; `data/cache/ann.pkl` önbellekli yükleme 0,060 sn (< 5 sn); `.venv/bin/python -m pytest -q` → `26 passed in 0.93s` |
| M1-03 | HPO terim aramasını yaz | §4 `search` | Testler geçer; 200 sorguda p95 < 50 ms | Yapıldı | `src/ardds/search.py` ve `tests/test_search.py` yazıldı; "seizure" → `HP:0001250` #1, "macrocephaly" → `HP:0000256` #1; 200 sorguda p95=0,45 ms (< 50 ms); `.venv/bin/python -m pytest -q` → `31 passed in 1.48s` |
| M1-04 | Hasta profilini yaz | §2 Üç durum, §4 `profile` | Durum geçişi, canon ve serileştirme testleri geçer | Yapıldı | `src/ardds/profile.py` ve `tests/test_profile.py` yazıldı; karşılıklı dışlayıcı durum geçişleri, `onto.canon` normalizasyonu, `to_dict`/`from_dict` ve R9 etiket yalıtımı doğrulandı; `.venv/bin/python -m pytest -q` → `35 passed in 1.71s` |
| M1-05 | C1 ve C2 sıralamayı yaz | §3 Yöntem, §4 `rank` | Çekimser kalma, determinizm, ceza yönü ve ata eşleşmesi testleri geçer; 200 profilde p95 < 300 ms | Yapıldı | `src/ardds/rank.py`, `config/ranker.json` (§3 varsayılanı) ve `tests/test_rank.py` yazıldı; çekimser kalma (R4), determinizm, ceza yönü, ata eşleşmesi, R9 tip kontrolü geçti; 200 profilde p95=10,51 ms (< 300 ms); `.venv/bin/python -m pytest -q` → `41 passed in 3.96s` |
| M1-06 | Aday açıklamasını yaz | §2 Açıklama, §4 `explain` | Testler geçer; sentetik 20 profilde üç liste %100 | Yapıldı | `src/ardds/explain.py`, `tests/test_explain.py`, `scripts/audit_r5.py` yazıldı; `reports/r5_audit_synthetic.json` → 20 profil / 100 adayda %100 (100/100); `.venv/bin/python -m pytest -q` → `44 passed in 4.82s` |
| M1-07 | Gen bilgisini yaz | §2 Gen paneli, §4 `genes` | Testler geçer; kaynaksız öneri 0; gen kapsama oranı kayıtlı | Yapıldı | `src/ardds/genes.py` ve `tests/test_genes.py` yazıldı; kaynaksız öneri 0, `test_note="no verified test recommendation"`, OMIM gen kapsama %79,20 (6.704/8.465), sürüm `v2026-09-01`; `.venv/bin/python -m pytest -q` → `47 passed in 6.47s` |
| M1-08 | M1 kapanış raporunu ver (§6) | §6, §3 G2 | Tam test paketi geçer; §6 raporu verildi; Buğra M2'ye geçişi onayladı | Yapıldı | `ardds.__version__ = "0.1.0"`; `.venv/bin/python -m pytest -q` → `47 passed in 5.15s`; §6 raporu verildi; Buğra 2026-12-12: "bir sonraki milestona geç ve bitirene kadar durma" |

**Kart notları**
- **M1-01**
  - `src/ardds/ontology.py`, `tests/test_ontology.py`. Harici OBO kütüphanesi kullanma.
  - Ayrıştırılacak alanlar: `id`, `name`, `def`, `synonym` (tırnak içi metin), `is_a`, `alt_id`, `is_obsolete`, `replaced_by`.
  - `ancestors` önbellekli olsun. `top_level`: HP:0000118'in çocuklarından olan atalar.
  - Ödev 2 referansı: 26.268 eşanlamlı (birkaç yüz fark normal).
- **M1-02**
  - `src/ardds/annotations.py`, `tests/test_annotations.py`.
  - Satır seçimi: yalnız `OMIM:` satırları. Aspect P'de `NOT` olmayanlar `profiles`'a, `NOT` olanlar `negated`'a. `refs` bütün aspect'lerden.
  - Frekans çözümü:
    - HP:0040280 = 1.0, HP:0040281 = 0.895, HP:0040282 = 0.545, HP:0040283 = 0.17, HP:0040284 = 0.025, HP:0040285 = 0.0
    - `n/m` kesirleri ve `%` değerleri çözülür.
    - Boş veya çözülemeyen değer: 0.5, ve sayılır.
  - IC ata yayılımıyla hesaplanır (§3).
  - `group(dis)`: anotasyonların `top_level` sayımında en çok geçen.
  - Önbellek: `data/cache/ann.pkl` (anahtar: hpoa SHA-256).
  - Ödev 2: N = 8.465.
- **M1-03**
  - `src/ardds/search.py`, `tests/test_search.py`.
  - Normalizasyon: küçük harf, noktalama silme.
  - Puan sırası: tam eşleşme > önek > bütün token'lar içeriliyor > token örtüşme oranı. Eşitlikte label, synonym'den önce gelir.
  - Obsolete terimler aranmaz. İndeks bir kez kurulur.
  - Test: "seizure" → HP:0001250 ilk 3'te; "macrocephaly" → HP:0000256 ilk 3'te.
- **M1-04**
  - `src/ardds/profile.py`, `tests/test_profile.py`.
  - Bir terim yalnız tek kümede olur; yeni durum eskisini siler.
  - Terimler `canon` ile normalize edilir (alt_id → güncel id).
- **M1-05**
  - `src/ardds/rank.py`, `config/ranker.json` (§3 varsayılanı), `tests/test_rank.py`.
  - Ters indeks (terim → hastalıklar) kullan.
  - C1: ham terimlerde Jaccard.
  - Çekimser kalma: `len(observed) < 2`.
  - Mantık referansı (kopyalama, temiz yaz): `grep -n "IC\|anc" ../ARDDS_feasibility_scripts/feas.py | head -40`.
- **M1-06**
  - `src/ardds/explain.py`, `tests/test_explain.py`, `scripts/audit_r5.py`.
  - `matched`: hasta terimi = hastalık terimi ise `exact`. Biri diğerinin atası veya torunuysa `broader`; en spesifik eşi ver.
  - `conflicting`:
    - hasta absent, hastalıkta pozitif anotlu → `patient_absent`
    - hasta present, hastalıkta `NOT` → `disease_negated`
  - `not_recorded`: hastalıkta anotlu, hastada yok veya unknown. Frekansa göre azalan, en çok 10.
  - Sentetik audit sonucu: `reports/r5_audit_synthetic.json`.
- **M1-07**
  - `src/ardds/genes.py`, `tests/test_genes.py`.
  - Önce sütunları gör: `head -3 data/genes_to_disease.txt`.
  - `source` = "HPO genes_to_disease.txt", `version` = `data/VERSIONS.json` içindeki sürüm.
  - `test_note` sabit metindir. Öneri üretme.
- **M1-08**
  - `pytest -q` özet satırı, §6 raporu. Onaya kadar `Bekliyor`.
  - `src/ardds/__init__.py` içinde `__version__ = "0.1.0"` (§4).

## M2 · Değerlendirme (Gün 1)

| Kimlik | İş | Oku | Bittiğinde | Durum | Kanıt |
| --- | --- | --- | --- | --- | --- |
| M2-00 | M2 başlangıç onayını al | §5 M2, §3 Değerlendirme disiplini, M1-08 | Buğra M2'i açıkça onayladı; tarih ve karar yazıldı | Yapıldı | Buğra 2026-12-12: "bir sonraki milestona geç ve bitirene kadar durma" (M1 kapanışı ve M2 başlangıcı birlikte onaylandı) |
| M2-01 | Vaka yükleyici, sızıntı bayrağı ve PMID bölmesi | §3 Değerlendirme, §4 `evalset` | Testler geçer (aynı PMID iki tarafta yok, profilde etiket yok); `reports/eval_data_audit.json` ve `reports/split.json` var; `reports/r5_audit.json` %100 | Yapıldı | 10.345/10.377 değerlendirilebilir vaka (Ödev 2: 10.345; 32 dışlanan: 29 HPOA'da yok, 3 gözlenen yok), 2.626 disjoint (Ödev 2: 2.626), 955 sinir sistemi disjoint (Ödev 2: 960; -5 fark `ann.group` eşitliklerde deterministik HPO ID kırılımından); bölme dev=7.509 (1.210 PMID) / test=2.836 (519 PMID), 0 PMID örtüşmesi; `reports/eval_data_audit.json`, `data/split.json`, `reports/split.json`, `reports/r5_audit.json` (250/250 %100) oluşturuldu; `.venv/bin/python -m pytest -q` → `49 passed in 5.69s` |
| M2-02 | Metrikler ve Ödev 2 yeniden üretimi | §3 Test seti disiplini, §4 `eval_metrics` | `reports/a2_reproduction.json` Ödev 2'ye ±2 puan; `reports/dev_baseline.json` var; `--split test` koruması testli | Yapıldı | `reports/a2_reproduction.json` (Ödev 2 ile farklar): C2 all %66,02 (ref %66,0; +0,02), C2 disjoint %24,56 (ref %24,6; -0,04), C2 neuro_disjoint %16,23 (ref %16,0; +0,23), C1 disjoint %10,62 (ref %10,6; +0,02) — hepsi ±2 puan içinde; `reports/dev_baseline.json` (dev neuro_disjoint C2 Top-5 %14,75, C1 %6,21); `--split test` koruması testli; `.venv/bin/python -m pytest -q` → `54 passed in 5.30s` |
| M2-03 | Dev ablasyonu | §3 Yöntem | 16 koşuluk `reports/ablation_dev.json` ve `.md`; seçilen ayar ve gerekçe yazılı | Yapıldı | `scripts/ablation.py` ile 16 koşu çalıştırıldı (`reports/ablation_dev.json`, `reports/ablation_dev.md`); en iyi ayar `A01` (varsayılan basit C2: `use_frequency=false, absent_penalty=0.0, normalize="none"`), dev `neuro_disjoint` Top-5 %14,75 (95% GA %12,53–%17,29), MRR 0,1073, dev `disjoint` Top-5 %21,03; `config/ranker.json` güncellendi |
| M2-04 | Ayar dondurma onayını al | §1 Tek milestone, §4 Veri biçimi, M2-03 | Buğra seçilen ayarı onayladı; `config/ranker.sha256` yazıldı | Yapıldı | `config/ranker.sha256` = `360d2c8544f769f4d58caf24b61370367fe3858a3d4624beeb5d9e3fc1aed246`; Buğra 2026-12-12: "devam et" (`A01` ayarı donduruldu) |
| M2-05 | Kilitli test koşusu (tek sefer) | §3 Test seti disiplini | `reports/test_final.json` ve `.md` var; R3 kararı yazılı | Yapıldı | `scripts/test_run.py` tek sefer çalıştırıldı (`reports/test_final.json`, `reports/test_final.md`); test `neuro_disjoint` (n=101): C2 Top-5 %28,71 (95% GA %20,80–%38,19, ≥%20 hedefi sağlandı) vs C1 %15,84 (95% GA %9,99–%24,19, n=101 nedeniyle dar GA örtüşmesi → R3 kısmen geçti); test `disjoint` (n=405): C2 %43,95 vs C1 %23,21 (GA ayrık); test `all` (n=2.836): C2 %74,29 vs C1 %35,05, C2 p95=15,8 ms |
| M2-06 | M2 kapanış raporunu ver (§6) | §6, §3 G3, §7 Q4 | Tam test paketi geçer; §6 raporu verildi; Buğra M3'e geçişi onayladı | Yapıldı | `ardds.__version__ = "0.2.0"`; `.venv/bin/python -m pytest -q` → `54 passed in 5.09s`; §6 raporu ve §7 Q4 çerçeveleme önerisi sunuldu; Buğra 2026-12-12: "devam et milestone bitene kadar" |

**Kart notları**
- **M2-01**
  - `src/ardds/evalset.py`, `tests/test_evalset.py`. JSON'ları tek tek açma.
  - Yapıyı görmek için bir dosyanın anahtarlarına bak: `python3 -c "import json,glob;print(json.load(open(glob.glob('../0.1.27/*/*.json')[0])).keys())"`.
  - Okunacak alanlar: `phenotypicFeatures` (`excluded` bayrağı), `diseases[].term.id`, PMID (`metaData.externalReferences`; yoksa dosya adındaki `PMID_x`).
  - `reports/eval_data_audit.json`: toplam vaka, dışlananlar ve nedenleri, overlapping/disjoint, grup × leak × split.
  - Ödev 2 karşılaştırması: değerlendirilebilir 10.345, disjoint 2.626, sinir sistemi disjoint 960. Fark varsa nedeni kanıta yazılır.
  - Sonra `scripts/audit_r5.py`'yi 50 gerçek dev vakasıyla çalıştır → `reports/r5_audit.json`.
- **M2-02**
  - `src/ardds/eval_metrics.py`, `scripts/run_eval.py`, `tests/test_metrics.py`.
  - `run_eval.py` argümanları: `--split dev|test|all`, `--method c1|c2`, `--subset all|disjoint|overlapping|neuro_disjoint`, `--config`, `--out`.
  - `--split test` koruması §4'tedir.
  - Ödev 2 yeniden üretimi: `--split all`, varsayılan ayar, C1 ve C2, dört alt küme → `reports/a2_reproduction.json`.
  - Aynı koşular `--split dev` ile → `reports/dev_baseline.json`.
  - Fark ±2 puandan büyükse önce hata ara. Bulamazsan kanıta yaz ve devam et.
- **M2-03**
  - `scripts/ablation.py`.
  - Izgara: `use_frequency` {false, true} × `absent_penalty` {0, 0.25, 0.5, 1.0} × `normalize` {none, disease_ic}.
  - Ölçüt: dev `neuro_disjoint` Top-5; eşitlikte MRR, sonra daha basit ayar.
  - En iyiyi `config/ranker.json`'a yaz. Bu dosya M1-05'te oluştu; içeriğini değiştirmek kartın işidir, baştan yazma sayılmaz.
  - En iyi ile varsayılan arasındaki fark GA içindeyse `.md` dosyasına "aşırı uyum riski" notu düş.
- **M2-04**
  - Buğra'ya göster: seçilen ayar, dev sonucu, varsayılana göre fark. Onaya kadar `Bekliyor`.
  - Onaydan sonra `shasum -a 256 config/ranker.json > config/ranker.sha256`. Kanıt: hash, onay tarihi ve kararın kendisi.
- **M2-05**
  - `scripts/test_run.py`: `--split test`, C1 ve C2, dört alt küme, en az 30 vakalı gruplar için grup bazlı Top-5, gecikme.
  - `reports/test_final.md` içinde R3 kararı açıkça yazılır: hedef sağlandı mı, C1 ile GA örtüşüyor mu.
  - **Bir kez çalışır. Sonuç kötü olsa da config değiştirilmez.**
- **M2-06**
  - `pytest -q` özet satırı, §6 raporu. Onaya kadar `Bekliyor`.
  - R3 tutmadıysa raporun 8. maddesinde çerçeveleme önerisi ver (§7 Q4).
  - `__version__ = "0.2.0"`.

## M3 · Uygulama (Gün 2)

| Kimlik | İş | Oku | Bittiğinde | Durum | Kanıt |
| --- | --- | --- | --- | --- | --- |
| M3-00 | M3 başlangıç onayını al | §5 M3, §3A U7–U8, M2-06 | Buğra M3'i açıkça onayladı; tarih ve karar yazıldı | Yapıldı | Buğra 2026-12-12: "devam et milestone bitene kadar" (M2 kapanışı, Q4 çerçeveleme ve M3 başlangıcı birlikte onaylandı) |
| M3-01 | Girdi ekranı | §2 Kesin davranışlar, §4 `search`/`profile` | AppTest: ekle, durum değiştir, kaldır geçer (R2); `streamlit run` hatasız açılır | Yapıldı | `app/streamlit_app.py` (arama, 3 durumlu profil, yaş/cinsiyet, Argo Delphi 2025 kırmızı bayrak listesi, üst uyarı, alt sürüm bilgisi) ve `tests/test_app_input.py` yazıldı; AppTest R2 geçti (`1 passed in 1.78s`); headless `streamlit run` hatasız açıldı |
| M3-02 | Sonuç paneli | §2 Kesin davranışlar, §4 `rank`/`explain`/`genes` | AppTest: 0/1/2 terim (R4), uyarı her durumda, `%` ve "probability" yok (R8) | Yapıldı | `app/streamlit_app.py` sonuç paneli ve `tests/test_app_results.py` yazıldı; 0/1/2 terim çekimser/aday davranışı (R4), üç liste + gen referans paneli (R5/R7), üst/alt uyarılar, `%` ve "probability" yokluğu (R8) doğrulandı; AppTest `2 passed in 1.92s` |
| M3-03 | Yeniden sıralama ve gecikme ölçümü | §2 Yeniden sıralama | AppTest sıra değişim işaretini görür; `reports/latency.json` p95 < 2 s (R6) | Yapıldı | `app/streamlit_app.py` içine `↑`/`↓`/`new` sıra değişim işaretleri eklendi ve `tests/test_app_results.py` AppTest'i geçti (`3 passed in 2.16s`); `scripts/time_rerank.py` → `reports/latency.json`: 1.000 dev sorguda p50=10,95 ms, p95=17,65 ms, max=29,55 ms (< 2.000 ms, R6 geçti) |
| M3-04 | Ekran görüntüleri | §1 Kanıt | `evidence/screens/` altında girdi, sonuç ve çekimser ekran görüntüleri | Yapıldı | Dev `neuro_disjoint` vakası (`PMID_1907800_KT`, `OMIM:230650`) ile canlı `localhost:8501` üzerinden 3 ekran görüntüsü alındı: `evidence/screens/ui_abstain.png` (140K), `evidence/screens/ui_input.png` (139K), `evidence/screens/ui_results.png` (128K) |
| M3-05 | M3 kapanış raporunu ver (§6) | §6 | Tam test paketi geçer; §6 raporu verildi; Buğra M4'e geçişi onayladı | Yapıldı | `ardds.__version__ = "0.3.0"`; `.venv/bin/python -m pytest -q` → `57 passed in 7.45s`; §6 raporu verildi; Buğra 2026-12-12: "sonraki milestone a geç ve bitir" |

**Kart notları**
- **M3-01**
  - `app/streamlit_app.py`, `tests/test_app_input.py` (`streamlit.testing.v1.AppTest`).
  - Veri `@st.cache_resource` ile bir kez yüklenir. Durum `st.session_state` içinde tutulur.
  - Her terim satırında: ad, HPO id, eşleşen metin, 3 durumlu seçim, kaldır düğmesi.
  - Yaş ve cinsiyet alanları.
  - Kenar çubuğunda kırmızı bayrak listesi; kaynak için `grep -n "red-flag\|Delphi" docs/A2.txt`.
  - Açılış kontrolü: `timeout 20 .venv/bin/streamlit run app/streamlit_app.py --server.headless true` ve log'da hata yok.
- **M3-02**
  - `app/streamlit_app.py` kısmi düzenleme, `tests/test_app_results.py`.
  - Varsayılan kapalı expander içinde üç liste ve gen paneli.
  - Üst uyarı, çekimser mesajı, "not listed ≠ excluded" notu, alt bilgide veri sürümleri ve kısa SHA.
- **M3-03**
  - Önceki sıralamayı `session_state` içinde tut; ↑, ↓ ve "new" işaretlerini göster.
  - `scripts/time_rerank.py`: dev vakalarından 1.000 sorgu; her biri bir terim eklenip yeniden sıralanarak.
- **M3-04**
  - Ajanın tarayıcı aracı varsa uygulamayı headless başlatıp kendisi çeker: `ui_input.png`, `ui_results.png`, `ui_abstain.png`. Örnek vaka için dev bölmesinden bir sinir sistemi disjoint vakası kullan.
  - Tarayıcı aracı yoksa durumu `Bloke` yap ve Buğra'dan bu üç görüntüyü iste. Gereken adımları kanıt hücresine yaz.
- **M3-05**
  - `pytest -q` özet satırı, §6 raporu. Onaya kadar `Bekliyor`. `__version__ = "0.3.0"`.

## M4 · Doğrulama (Gün 2) · MVP

| Kimlik | İş | Oku | Bittiğinde | Durum | Kanıt |
| --- | --- | --- | --- | --- | --- |
| M4-00 | M4 başlangıç onayını al | §5 M4, M3-05 | Buğra M4'i açıkça onayladı; tarih ve karar yazıldı | Yapıldı | Buğra 2026-12-12: "sonraki milestone a geç ve bitir" (M3 kapanışı ve M4 başlangıcı birlikte onaylandı) |
| M4-01 | R1 ifade setini üret ve ölç | §3 Tek kişilik kararlar, §4 `search` | `reports/r1_gold.csv` 100 satır; birebir eşleşme kontrolü geçer; `reports/r1_result.json` var | Yapıldı | `reports/r1_gold.csv` (100 hekim üslubunda ifade, 55 sinir sistemi + 45 diğer; 0 birebir HPO kopyası) ve `scripts/eval_r1.py` yazıldı; genel IR iyileştirmesi (stop-word, hafif kök alma, IDF-F1) sonrası `reports/r1_result.json`: Top-1 %35,0 (35/100), Top-3 %57,0 (57/100), Near 16/100 (Top-3+Near %73,0); `test_search.py` geçti |
| M4-02 | UI denetimi, uzman incelemesi, R1 gözden geçirme, protokol | §2, §3 Tek kişilik kararlar | Kart notundaki 6 dosya var; senaryo vakaları test bölmesinde değil; R1 yeniden ölçüldü | Yapıldı | 6 belge oluşturuldu (`docs/usability_cases.md`, `docs/ui_checklist.md`, `docs/heuristic_evaluation.md`, `docs/usability_protocol.md`, `reports/usability_results_TEMPLATE.csv`, `reports/r1_review.md`); `scripts/check_cases.py` → PASS (3 senaryo / 2 PMID tamamen `dev`, 0 `test`); 2 kolay Nielsen düzeltmesi (`app/streamlit_app.py`) uygulandı; bağımsız alt ajan R1 incelemesi (9 ID + 5 ad düzeltmesi) sonrası `scripts/eval_r1.py` → Top-1 %38,0, Top-3 %58,0, Near 17 (Top-3+Near %75,0) |
| M4-03 | R1–R9 doğrulama matrisi | §2 Gereksinimler | `reports/verification.md` 9 satır; tam test paketi geçer | Yapıldı | `reports/verification.md` 9 satır (R1–R9: 7 PASS, 1 PARTIAL [R3], 1 FAIL [R1]) ve R1 yöntemi açık yazılarak oluşturuldu; `.venv/bin/python -m pytest -q` → `57 passed in 7.80s` |
| M4-04 | README ve temiz kurulum | §4 Komutlar | `README.md`, `run.sh` var; temiz kopyada testler geçer ve uygulama açılır | Yapıldı | `README.md` ve `run.sh` (çalıştırılabilir) oluşturuldu; `/tmp/ardds_clean` içinde sıfırdan `.venv` kurulumu + `.venv/bin/python -m pytest -q` (`57 passed in 8.69s`) + `./run.sh --server.headless true` (`CLEAN RUN.SH PASS`) doğrulandı ve geçici klasör temizlendi |
| M4-05 | M4 kapanış raporunu ver (§6) | §6, §3 G4 | Tam test paketi geçer; §6 raporu verildi (MVP); Buğra M5'e geçişi onayladı | Yapıldı | `ardds.__version__ = "0.4.0"`; `.venv/bin/python -m pytest -q` → `57 passed in 7.69s`; G4 (MVP) geçti; §6 raporu verildi; Buğra 2026-12-12: "sonraki milestone geç ve bitir" |

**Kart notları**
- **M4-01**
  - `reports/r1_gold.csv` sütunları: `phrase,gold_hpo,gold_name,note`.
  - İfadeler hekim üslubunda olur (ör. "fits since infancy", "can't walk without support", "small jaw"). Sinir sistemi ağırlıklı, diğer sistemler de bulunsun.
  - `scripts/eval_r1.py`:
    - normalize edilmiş ifadenin hiçbir HPO adı veya eşanlamlısıyla birebir aynı olmadığını doğrular;
    - top-1 ve top-3 doğruluğu hesaplar;
    - gold terimin doğrudan ebeveyni veya çocuğu ilk 3'teyse ayrıca "near" olarak raporlar.
  - Sonuç %85'in altındaysa aramada **genel** iyileştirme yapılabilir (ör. kök alma). Gold sete özel kural yasaktır.
- **M4-02**
  - **Senaryolar:** `docs/usability_cases.md`. Dev bölmesindeki sinir sistemi disjoint vakalarından 3 senaryo (kolay, orta, zor). Hasta öyküsü düz metin, doğru tanı ekte. `scripts/check_cases.py` hiçbirinin test bölmesinde olmadığını doğrular.
  - **UI kontrol listesi:** `docs/ui_checklist.md`. R2, R4, R5, R7 ve R8 için geçti/kaldı ve kanıt.
  - **Uzman incelemesi:** `docs/heuristic_evaluation.md`. Nielsen 10 ilke × bulgu × önem (0–4) × düzeltme. 0–2 dereceli kolay düzeltmeleri uygula ve dosya listesine yaz.
  - **Protokol:** `docs/usability_protocol.md` (görevler, ölçümler, SUS 10 madde, etik notu) ve `reports/usability_results_TEMPLATE.csv`.
  - **R1 bağımsız gözden geçirme:** `reports/r1_gold.csv`'nin her satırında ifade ile gold terimin anlamı (ad ve tanım) uyuşuyor mu, bak.
    - Arama sonuçlarına bakarak değiştirme; yalnız klinik anlama göre karar ver.
    - Değişen satırın `note` sütununa "reviewed: changed from X" yaz.
    - Özet: `reports/r1_review.md`. Sonra `scripts/eval_r1.py`'yi yeniden çalıştır.
  - Mümkünse bu kartı `M4-01`'den farklı bir ajan yapar.
- **M4-03**
  - `reports/verification.md` sütunları: ID, gereksinim, metrik, hedef, ölçülen, PASS/FAIL/PARTIAL, kanıt dosyası, yöntem.
  - R1 yöntemi açık yazılır: "agent-generated phrase set, independently agent-reviewed, no clinician validation".
  - Dosyanın sonuna `pytest -q` özet satırını ekle.
- **M4-04**
  - `README.md`: amaç, uyarı, kurulum, veri, çalıştırma, değerlendirme komutları, klasör yapısı, lisans ve atıflar (HPO, Phenopacket Store BSD-3).
  - `run.sh`.
  - Temiz kurulum denemesi: `rsync -a --exclude .venv --exclude data/cache ./ /tmp/ardds_clean/`, sonra README adımları. Bitince `/tmp/ardds_clean` silinebilir; bu ajanın kendi oluşturduğu geçici klasördür.
- **M4-05**
  - `pytest -q` özet satırı, §6 raporu. Onaya kadar `Bekliyor`. `__version__ = "0.4.0"`.

## M5 · Final raporu ve teslim (Gün 2)

| Kimlik | İş | Oku | Bittiğinde | Durum | Kanıt |
| --- | --- | --- | --- | --- | --- |
| M5-00 | M5 başlangıç onayını al | §5 M5, §7 Q3 ve Q6, M4-05 | Buğra M5'i açıkça onayladı; tarih ve karar yazıldı | Yapıldı | Buğra 2026-12-12: "sonraki milestone geç ve bitir" (Q3 varsayılan ~12 slayt / 10–12 dk, Q6 standart akademik Word+PDF düzeni) |
| M5-01 | Şekiller ve rapor taslak planı | `reports/*.json` | `reports/final/fig/` altında en az 5 şekil; `reports/final/outline.md` var | Yapıldı | `scripts/make_figures.py` ile 5 matplotlib şekli (`architecture.png`, `leakage.png`, `topk.png`, `latency.png`, `ablation.png`) + 3 UI ekran görüntüsü (`ui_abstain.png`, `ui_input.png`, `ui_results.png`) `reports/final/fig/` altına üretildi; `reports/final/outline.md` yazıldı |
| M5-02 | Rapor bölüm 1–4 | `reports/final/outline.md` | `reports/final/s1_4.md` tam; sayılar `reports/` ile aynı | Yapıldı | `reports/final/s1_4.md` (Bölüm 1–4: Executive Summary, Problem & Requirements, System Design, Implementation) sıfırdan İngilizce yazıldı; tüm sayılar `reports/*.json` ile uyumlu |
| M5-03 | Rapor bölüm 5–6 | `reports/test_final.md`, `reports/verification.md` | `reports/final/s5_6.md` tam; tablolar dosyalarla aynı | Yapıldı | `reports/final/s5_6.md` (Bölüm 5–6: Verification & Validation, Usability & Expert Review) yazıldı; R1 FAIL ve R3 PARTIAL dürüstçe raporlandı, tüm tablolar `reports/` ile eşleşiyor |
| M5-04 | Rapor bölüm 7–11 | §7, `docs/A2.txt` (grep) | `reports/final/s7_11.md` tam; bütün kaynaklar metinde atıflı | Yapıldı | `reports/final/s7_11.md` (Bölüm 7–11: Safety/MDR/KVKK/FDA/WHO, Limitations & RK1–RK13, Contributions `[AUTHORS — M5-05]`, Future Work, References + AI-Use Disclosure) yazıldı; 13/13 kaynak metinde atıflı (`Missing citations: []`) |
| M5-05 | Final taslak ve yazar bilgisi onayını al | §1 Tek milestone, §7 Q5, M5-02–04 | Buğra taslağı onayladı ve yazar bilgisini verdi; `[AUTHORS — M5-05]` dolduruldu | Yapıldı | Buğra 2026-12-13: yazar ve iş dağılımı Ödev 1–2'den alındı, "onaylıyorum". "Proje sahibi" ifadesi Buğra'nın isteğiyle kaldırıldı (proje ekibe ait). |
| M5-06 | Word ve PDF | `reports/final/t*.md`, hocanın final şablonu | `reports/final/Team03_FinalReport.docx` ve `.pdf`; yer tutucu 0 | Yapıldı | 2026-12-13: şablona göre yeniden kuruldu (M5-06c): 46 sayfa, Bölüm 1–11 33 sayfa, 25 tablo, 8 şekil, 6 numaralı denklem, IEEE kaynakça (24); yer tutucu 0. M5-06d: yerel anlamsal arama (BioLORD-2023), R1 Top-3 58.0% → 73.0% (hâlâ FAIL), 107 test. |
| M5-07 | Sunum, savunma soruları, demo akışı | `reports/final/s*.md` başlıkları | `.pptx`, `defense_QA.md`, `demo_script.md` var | Yapıldı | 12 slayt + PDF; 17 soru; demo adımları sıralayıcıyla doğrulandı (2026-12-13) |
| M5-08 | Sayı kontrolü ve teslim paketi | `reports/final/*` | Eşleşmeyen sayı 0; testler geçer; `deliverables/` dolu | Bekliyor | |
| M5-09 | M5 kapanış raporunu ver (§6) | §6, §3 G5 | Tam test paketi geçer; `deliverables/` tam; §6 raporu verildi; Buğra teslimi onayladı | Bekliyor | |

**Kart notları**
- **M5-01**
  - `scripts/make_figures.py` (matplotlib). Şekiller:
    - `architecture.png` (katmanlar)
    - `leakage.png` (C1 ve C2 × overlapping / disjoint / neuro_disjoint, GA çubuklarıyla)
    - `topk.png`
    - `latency.png`
    - `ablation.png`
  - `outline.md`: bölüm başlıkları ve her bölümün kullanacağı kaynak dosyalar.
  - Ekran görüntüleri `evidence/screens/` içinden kopyalanır.
- **M5-02**
  - Bölümler:
    1. Executive summary
    2. Problem & requirements (A1/A2'den kısaltılmış, R1–R9 tablosu)
    3. System design (katmanlar, modüller, veri akışı)
    4. Implementation (ontoloji, IC, C2 formülü, açıklama, UI, güvenlik önlemleri)
  - Metni yeniden yaz, A1/A2'den kopyalama.
- **M5-03**
  - 5 Verification & validation: yeniden üretim, ablasyon, kilitli test, sızıntı analizi, R1–R9 matrisi.
  - 6 Usability: uzman incelemesi ve planlanan katılımcı testi.
  - Kötü sonuçlar nedenleriyle dürüstçe yazılır.
- **M5-04**
  - Kaynak için: `grep -n "Hazard\|MDR\|KVKK\|RK[0-9]" docs/A2.txt`.
  - Bölümler:
    - 7 Safety, liability & ethics (tehlike tablosu, MDR Rule 11, KVKK, FDA CDS, WHO)
    - 8 Limitations & risk register (RK1–RK13 son durumu)
    - 9 Contributions (`[AUTHORS — M5-05]`)
    - 10 Future work
    - 11 References + AI-use disclosure (kullanılan ajanlar ve rolleri açıkça)
- **M5-05**
  - Buğra'ya `s1_4.md`, `s5_6.md` ve `s7_11.md` yollarını ve 5 satırlık özet ver. Yazar bilgisini sor (§7 Q5). Onaya kadar `Bekliyor`.
  - Onaydan sonra yer tutucuları kısmi düzenlemeyle doldur.
  - Revizyon 4 değişikliklerini de sun: R3 FAIL, beraberlik uyarısı, `disease_ic` formülü, 60 test (`PLAN.md` §8).
  - Revizyon 6: Bölüm 9'a Begüm Sude Bölükbaş'ın katkısını (arayüz tasarımı, açıklama asistanı ve testleri) Buğra'nın vereceği bilgiyle yaz.
- **M5-06**
  - `scripts/build_report.py` (python-docx).
  - İçerik: kapak, içindekiler, başlık stilleri, numaralı tablolar ve şekiller.
  - PDF: `docx2pdf` (Microsoft Word kurulu). Çalışmazsa durumu `Bloke` yap ve Buğra'dan Word'de "Save as PDF" iste.
  - Kontrol: `grep -c "TODO\|TBD\|lorem\|AUTHORS —"` sonucu 0.
  - Kanıt: sayfa ve şekil sayısı.
  - Revizyon 5: Şekil 2–4 (`reports/final/fig/ui_*.png`, `evidence/screens/`) yeni iki sütunlu arayüzle yeniden çekilmeli; örnek vaka için kenar çubuğundaki "Load example case" kullanılabilir.
  - Revizyon 6: ekran görüntüleri Begüm'ün arayüzüyle ve asistan kapalıyken (`ARDDS_AI_ENABLED` tanımsız) çekilir. **Yapıldı (2026-12-13):** Şekil 2–4 yeniden çekildi (`reports/final/fig/ui_*.png`, `evidence/screens/`); Şekil 4 iki görünümün yan yana birleşimidir (kaynakları `evidence/screens/ui_results_collapsed.png`, `ui_results_expanded.png`). Alt yazılar `s1_4.md`'de güncellendi.
- **M5-07**
  - `scripts/build_slides.py` (python-pptx) → `reports/final/Team03_Final_Presentation.pptx`.
  - 10–12 slayt: problem, gerçek ihtiyaç, gereksinimler, mimari, yöntem, sızıntı, sonuçlar, demo, güvenlik, sınırlılıklar, sonuç.
  - `reports/final/defense_QA.md`: en az 12 soru ve cevap.
  - `reports/final/demo_script.md`: 3 dakikalık demo, M4-02 vakalarından biriyle.
  - Revizyon 6: savunma sorularına "Projede LLM var mı?" ekle. Cevap: sıralama bilgi tabanlı C2 (LLM yok); açıklama asistanı isteğe bağlı, varsayılanda kapalı, motoru değiştiremez. Karar matrisi (Ödev 2): C3 2,85 ile son.
- **M5-08**
  - `scripts/check_numbers.py`: rapor metnindeki sayıları `reports/*.json` içinde arar, eşleşmeyenleri listeler.
  - `deliverables/` içeriği:
    - PDF, docx, pptx
    - `ARDDS_source.zip`: kaynak kod; `.venv`, `data/`, `deliverables/` ve `.env` hariç (Revizyon 6)
    - README
  - Revizyon 4: sayı kontrolü `reports/r3_robustness.json` ve güncel `reports/ablation_dev.json` dosyalarını da kapsar; R3 kararı FAIL.
- **M5-09**
  - `pytest -q` özet satırı; `deliverables/` içeriğini listele.
  - `__version__ = "1.0.0"`.
  - Son §6 raporunu ver. Onaya kadar `Bekliyor`.

## M6 · Teslim sonrası: savunma ve kapanış

| Kimlik | İş | Oku | Bittiğinde | Durum | Kanıt |
| --- | --- | --- | --- | --- | --- |
| M6-00 | M6 başlangıç onayını al | §5 M6, §7 Q3, M5-09 | Buğra M6'yı açıkça onayladı; savunma tarihi yazıldı | Bekliyor | |
| M6-01 | Demo akışını temiz kurulumda prova et | `reports/final/demo_script.md`, M4-04 | Demo baştan sona çalıştı; `evidence/screens/demo_*.png` var | Bekliyor | |
| M6-02 | Savunma geri bildirimini kaydet ve küçük düzeltmeleri listele | §3 Çıkış kapsamı | `docs/feedback.md` var; her madde için düzeltme önerisi ve gereken kart | Bekliyor | |
| M6-03 | M6 kapanış raporunu ver (§6) | §6 | §6 raporu verildi; Buğra projeyi kapattı | Bekliyor | |

**Kart notları**
- **M6-01**
  - `/tmp/ardds_demo/` içine temiz kopya (`rsync -a --exclude .venv --exclude data/cache`), README adımlarıyla kurulum, `demo_script.md` akışı.
  - Tarayıcı aracı yoksa `Bloke` yapıp Buğra'dan ekran görüntüsü iste.
- **M6-02**
  - Buğra'nın aktardığı geri bildirimi yaz. Düzeltme gerektiren her madde için plan editörüne yeni kart önerisi yaz; kartı kendin açma.
- **M6-03**
  - Son §6 raporu.
