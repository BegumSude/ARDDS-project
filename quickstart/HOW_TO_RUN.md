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

## 3. Testleri Çalıştırma (İsteğe Bağlı Kontrol)

```bash
cd /Users/bugra/Desktop/interdisciplinary/ARDDS
.venv/bin/python -m pytest -q
```

---

## 4. Durdurma

Terminalde `Ctrl + C` tuşlarına bas.
