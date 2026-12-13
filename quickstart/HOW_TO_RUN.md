# ARDDS · Projeyi Ayağa Kaldırma (Sade ve Öz Kılavuz)

Tüm komutlar `/Users/bugra/Desktop/interdisciplinary/ARDDS` klasörü içinden çalıştırılır.

## 1. Hızlı Başlatma (Ortam Kuruluysa — Tek Komut)

```bash
cd /Users/bugra/Desktop/interdisciplinary/ARDDS
./run.sh
```

veya doğrudan:

```bash
cd /Users/bugra/Desktop/interdisciplinary/ARDDS
.venv/bin/streamlit run app/streamlit_app.py
```

Tarayıcıda aç: **http://localhost:8501**

> Alternatif: Bu klasördeki `./quickstart/start.sh` dosyasını da çalıştırabilirsin.

---

## 2. Sıfırdan Kurulum (Yeni Bilgisayar / Temiz Kopya)

```bash
cd /Users/bugra/Desktop/interdisciplinary/ARDDS
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/pip install -e .
.venv/bin/python scripts/setup_data.py
./run.sh
```

---

## 2b. Anlamsal Arama (İsteğe Bağlı, Bir Kez Yapılır)

Bu adım yapılmasa da uygulama çalışır; bulgu araması o zaman yalnız kelime eşleştirmesiyle olur. Anlamsal arama, yazılan bulguyu **anlamına göre** de HPO terimine eşler (ör. "clouding of the eye lens" → *Cataract*). Model senin bilgisayarında, uygulamanın içinde çalışır; internete veri gitmez.

```bash
cd /Users/bugra/Desktop/interdisciplinary/ARDDS
.venv/bin/pip install -r requirements-semantic.txt
.venv/bin/python scripts/setup_embeddings.py
./run.sh
```

- `requirements-semantic.txt`: `torch` ve `sentence-transformers` paketlerini kurar.
- `scripts/setup_embeddings.py`: biyomedikal modeli **BioLORD-2023**'ü Hugging Face'ten `data/models/BioLORD-2023/` klasörüne indirir (yaklaşık 419 MB, ilk sefer internet gerekir) ve 19,894 HPO teriminin ad ve eşanlamlılarını bir kez vektöre çevirir (`data/cache/hpo_embeddings_biolord.npz`; M1 Pro'da yaklaşık 2 dakika). Tekrar çalıştırmak gerekmez.
- Sonra uygulama her açılışta bu hazır dosyaları kendiliğinden kullanır; ayrıca bir şey başlatılmaz. İlk aramada model birkaç saniyede yüklenir, sonraki aramalar milisaniyeler sürer.
- Model veya vektör dosyası yoksa (ya da paketler kurulmadıysa) uygulama hata vermez, kelime aramasıyla devam eder.
- Geçici olarak kapatmak için: `ARDDS_EMBED_BACKEND=none ./run.sh` (uygulama yalnız kelime aramasıyla açılır).

Ölçülen fark (100 ifadelik R1 seti, doğru terim ilk 3'te): yalnız kelime 58.0%, anlamsal arama ile 73.0% (hedef 85%, R1 hâlâ geçmiyor).

---

## 3. Testleri Çalıştırma (İsteğe Bağlı Kontrol)

```bash
cd /Users/bugra/Desktop/interdisciplinary/ARDDS
.venv/bin/python -m pytest -q
```

---

## 4. Durdurma

Terminalde `Ctrl + C` tuşlarına bas.
