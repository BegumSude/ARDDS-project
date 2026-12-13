# ARDDS · Ajan çalışma kuralları

## Yetki
- Ürün kuralı, milestone sınırı ve kabul ölçütünün tek kaynağı `PLAN.md`'dir; sahibi Buğra'dır.
- Planı yalnız Buğra veya yetkilendirdiği plan editörü (Claude) değiştirir.
- Geliştirme ajanı (Claude, Antigravity veya başkası) kartları uygular. Planı, kart tanımını, sırayı ve kabul koşulunu değiştirmez. Çelişki görürse durur ve sorar.
- Aynı anda yalnız bir ajan çalışır.

## Kapsam
- Yalnız kartın gerektirdiği dosyalar değişir.
- İlgisiz düzenleme, bağımlılık yükseltmesi veya mimari değişiklik gerekirse önce gerekçe, etki ve öneri sunulur.
- Buğra'nın veya başka bir ajanın yaptığı değişiklikler korunur; başka işin dosyası geri alınmaz.

## Geri alınamaz işlem
- Sürüm kontrolü olmadığı için yapılan değişiklik geri alınamaz.
- Dosya veya klasör silmeden, bir dosyayı baştan yazmadan ya da toplu değişiklik yapmadan önce neyi değiştireceğini söyle ve onay bekle.
- `../0.1.27/`, `../ARDDS_feasibility_scripts/` ve ödev dosyaları salt-okunurdur.

## Başlangıç
- Okuma sırası: `PLAN.md` §8 ve `HANDOFF.md` → `WORKBOARD.md`'deki sıradaki görev → kartın "Oku" hücresi ve kart notu → gerekirse `WORKLOG.md`'de önceki işin kaydı.
- Bir oturumda bir kart.

## Teslim
- Bitiş koşulu komut çalıştırılarak doğrulanır (`.venv/bin/python -m pytest -q`).
- Pano ve günlük güncellenir. Günlüğe değişen dosyaların tam listesi yazılır.
- Başarısız veya çalıştırılmamış kontrol açıkça yazılır.
- Engel varsa kart `Bloke` olur.
- Milestone sonunda `PLAN.md` §6 raporu verilir ve onay beklenir. Yedek alınmaz; bu yüzden geri alınamaz işlem kuralı sıkı uygulanır.
- Kod sohbette gösterilmez; Buğra'ya en çok 5 satır özet verilir.
