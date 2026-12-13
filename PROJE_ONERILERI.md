# ARDDS · Proje Önerileri (İsteğe Bağlı / Beklemede)

> **KURAL:** Bu dosyadaki öneriler ve geliştirme fikirleri **yalnızca kayıt amaçlıdır**. Kullanıcı (Buğra) tarafından açıkça ve özellikle istenmedikçe hiçbir geliştirme ajanı bu dosyadaki maddeleri uygulamamalıdır.

---

## Öneri 1 · %100 Türkçe Klinik Bulgu Araması ve Türkçe Çıktı Desteği

- **Tarih:** 2026-12-12
- **Durum:** Beklemede (Mevcut sürümde yalnız arayüz metinleri EN/TR geçişlidir; HPO terim araması ve fenotip adları İngilizcedir — `PLAN.md` §3 ile uyumlu).
- **Amaç:** Kullanıcı Türkçe moda geçtiğinde klinik bulguları Türkçe arayabilmesi (ör. *"nöbet"*, *"kas güçsüzlüğü"*, *"küçük baş"*) ve sonuç panelindeki `Eşleşen / Çelişen / Kaydedilmemiş` bulguların Türkçe görüntülenmesi.

### Değerlendirilen Yaklaşımlar

1. **Seçenek A — Resmi HPO Türkçe Çevirisi (`hp-tr`) + Yerel `data/hpo_tr.json` Sözlüğü *(Önerilen)***
   - HPO'nun resmi uluslararası çeviri dosyası (varsa) `scripts/setup_data.py` ile indirilir; ek olarak en sık kullanılan pediatrik/nöroloji HPO terimleri için yerel `data/hpo_tr.json` (`HP:xxxxxxx -> Türkçe ad + eşanlamlılar`) hazırlanır.
   - `search.py` TR modunda hem Türkçe ad/eşanlamlılarda hem İngilizce HPO'da arama yapar; sonuç kartlarında Türkçe karşılığı olan terimler Türkçe (yanında `HP:xxxxxxx` koduyla), olmayan nadir terimler İngilizce adıyla gösterilir.
   - **Artılar:** %100 yerel ve çevrimdışı, <5 ms gecikme (R6 < 2 s etkilenmez), yeni ağır bağımlılık yok, deterministik, mevcut kilitli değerlendirme (`M2-05`) ve testler bozulmaz.
   - **Eksiler:** 19.894 HPO teriminin tamamı yerine sözlük kapsamındaki terimler Türkçeleşir.

2. **Seçenek B — Yerel Çeviri Modeli (`Helsinki-NLP/opus-mt-tr-en` & `en-tr` veya Yerel LLM)**
   - Türkçe girdi yerelde İngilizceye çevrilip HPO'da aranır; dönen bulgu ve açıklamalar yerelde Türkçeye çevrilir.
   - **Artılar:** 19.894 terimin tamamında ve serbest Türkçe ifadelerde çalışır.
   - **Eksiler:** ~600 MB–1 GB model + `torch`/`transformers` bağımlılığı gerekir, R6 gecikmesi artar, tıbbi terim çeviri hatası riski doğar ve `PLAN.md` §3 kapsam dışıdır.
