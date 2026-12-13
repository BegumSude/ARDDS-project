# ARDDS · Dev Ablasyon Raporu (M2-03)

> **Revizyon 4 notu (2026-12-12):** Plan `normalize="disease_ic"` formülünü tanımlamamıştı. İlk uygulama skoru hastalığın toplam IC'sine bölüyordu; bu, 1–2 terimli hastalıkları aşırı kayırdı ve satırlar %0,00–%0,23 çıktı. Formül, yaygın uzunluk normalizasyonu olan **toplam IC'nin kareköküne bölme** olarak tanımlandı (`PLAN.md` §3A U4) ve tablo yalnız dev bölmesinde yeniden üretildi. Seçilen ayar (A01) ve dondurulmuş config değişmedi (SHA-256 aynı); kilitli test sonucu etkilenmez.

- **Tarih (UTC):** 2026-12-12T09:46:33.409762+00:00
- **Ölçüt:** dev `neuro_disjoint` (n=854) Top-5 → eşitlikte MRR → daha basit ayar.
- **Seçilen ayar (`A01`):** `use_frequency=False`, `freq_floor=0.1`, `absent_penalty=0.0`, `normalize=none`
- **Dev `neuro_disjoint` Top-5:** 14.75% (95% GA: 12.53%–17.29%), MRR=0.1073
- **Varsayılana (`A01`) göre fark:** +0.00 puan (varsayılan Top-5: 14.75%, 95% GA: 12.53%–17.29%)
- **Not:** Aşırı uyum riski: En iyi ayarın dev neuro_disjoint Top-5 %95 güven aralığı (12.53%–17.29%) varsayılan ayarın %95 güven aralığıyla (12.53%–17.29%) örtüşmektedir (fark +0.00 puan).

## 16 Koşuluk Ablasyon Tablosu (Dev Bölmesi)

| ID | use_freq | absent_pen | normalize | neuro_disj Top-1 | neuro_disj Top-5 | neuro_disj 95% GA | neuro_disj MRR | disjoint Top-5 | p95 (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A01 **(seçilen)** | False | 0.0 | none | 5.62% | 14.75% | 12.53%–17.29% | 0.1073 | 21.03% | 13.5 |
| A03 | False | 0.25 | none | 4.68% | 12.76% | 10.69%–15.17% | 0.0949 | 19.72% | 14.3 |
| A05 | False | 0.5 | none | 4.10% | 11.59% | 9.62%–13.91% | 0.0860 | 18.51% | 14.4 |
| A07 | False | 1.0 | none | 3.63% | 10.07% | 8.23%–12.27% | 0.0781 | 15.89% | 14.1 |
| A09 | True | 0.0 | none | 3.86% | 9.13% | 7.38%–11.25% | 0.0763 | 17.65% | 37.2 |
| A11 | True | 0.25 | none | 3.51% | 8.43% | 6.75%–10.49% | 0.0696 | 16.88% | 40.5 |
| A02 | False | 0.0 | disease_ic | 2.69% | 7.85% | 6.22%–9.84% | 0.0629 | 10.09% | 14.7 |
| A13 | True | 0.5 | none | 2.93% | 7.49% | 5.91%–9.46% | 0.0621 | 16.03% | 40.1 |
| A04 | False | 0.25 | disease_ic | 2.93% | 7.49% | 5.91%–9.46% | 0.0613 | 9.68% | 15.7 |
| A06 | False | 0.5 | disease_ic | 3.28% | 7.26% | 5.70%–9.20% | 0.0616 | 9.05% | 15.7 |
| A08 | False | 1.0 | disease_ic | 3.04% | 6.79% | 5.29%–8.68% | 0.0583 | 8.06% | 15.6 |
| A15 | True | 1.0 | none | 2.11% | 6.67% | 5.19%–8.55% | 0.0541 | 14.14% | 40.3 |
| A10 | True | 0.0 | disease_ic | 1.29% | 5.62% | 4.27%–7.37% | 0.0453 | 8.28% | 38.9 |
| A12 | True | 0.25 | disease_ic | 1.17% | 4.92% | 3.66%–6.58% | 0.0420 | 7.65% | 44.4 |
| A14 | True | 0.5 | disease_ic | 1.05% | 4.80% | 3.56%–6.45% | 0.0400 | 7.38% | 40.9 |
| A16 | True | 1.0 | disease_ic | 1.05% | 4.22% | 3.06%–5.78% | 0.0368 | 6.62% | 41.4 |
