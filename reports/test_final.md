# ARDDS · Kilitli Test Bölmesi Final Sonuçları (M2-05)

- **Tarih (UTC):** 2026-12-12T01:27:19.024364+00:00
- **Dondurulmuş ayar SHA-256:** `360d2c8544f769f4d58caf24b61370367fe3858a3d4624beeb5d9e3fc1aed246`
- **Ayar:** `use_frequency=False`, `freq_floor=0.1`, `absent_penalty=0.0`, `normalize=none`
- **Test bölmesi:** n=2836 vaka (tek seferlik kilitli koşu; sonuç ne olursa olsun ayar değiştirilmez)

## R3 Kararı

- **Karar:** **KISMEN / HEDEF TUTMADI (hedef ≥%20 sağlandı; C1 %95 GA ile örtüşüyor)**
- **Test `neuro_disjoint` (n=101):**
  - **C2:** Top-5 = **28.71%** (95% GA: 20.80%–38.19%), MRR = 0.1983
  - **C1:** Top-5 = **15.84%** (95% GA: 9.99%–24.19%), MRR = 0.1025
- **Test `disjoint` (n=405):** C2 Top-5 = **43.95%** (95% GA: 39.20%–48.82%) vs C1 **23.21%** (95% GA: 19.36%–27.56%)

## Dört Alt Küme Özeti (Test Bölmesi)

| Yöntem | Alt küme | n | Top-1 | Top-3 | Top-5 | Top-5 %95 GA | MRR | p50 (ms) | p95 (ms) |
| --- | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| C1 | all | 2836 | 24.61% | 31.73% | 35.05% | 33.31%–36.82% | 0.3067 | 3.5 | 5.0 |
| C1 | disjoint | 405 | 11.60% | 19.01% | 23.21% | 19.36%–27.56% | 0.1765 | 3.4 | 5.0 |
| C1 | overlapping | 2431 | 26.78% | 33.85% | 37.02% | 35.12%–38.96% | 0.3283 | 3.6 | 5.0 |
| C1 | neuro_disjoint | 101 | 5.94% | 7.92% | 15.84% | 9.99%–24.19% | 0.1025 | 3.4 | 5.2 |
| C2 | all | 2836 | 58.99% | 69.32% | 74.29% | 72.65%–75.87% | 0.6592 | 9.6 | 15.8 |
| C2 | disjoint | 405 | 28.15% | 37.78% | 43.95% | 39.20%–48.82% | 0.3599 | 9.3 | 13.6 |
| C2 | overlapping | 2431 | 64.13% | 74.58% | 79.35% | 77.70%–80.91% | 0.7091 | 9.7 | 16.1 |
| C2 | neuro_disjoint | 101 | 11.88% | 21.78% | 28.71% | 20.80%–38.19% | 0.1983 | 9.1 | 13.1 |

## Grup Bazlı C2 Sonuçları — Test Disjoint (n ≥ 30)

| Grup ID | Organ Sistemi | n | Top-1 | Top-5 | Top-5 %95 GA | MRR |
| --- | --- | ---: | ---: | ---: | --- | ---: |
| HP:0000152 | Abnormality of head or neck | 128 | 18.75% | 28.91% | 21.76%–37.28% | 0.2513 |
| HP:0000707 | Abnormality of the nervous system | 101 | 11.88% | 28.71% | 20.80%–38.19% | 0.1983 |
| HP:0033127 | Abnormality of the musculoskeletal system | 93 | 48.39% | 69.89% | 59.93%–78.27% | 0.5764 |
| HP:0002086 | Abnormality of the respiratory system | 35 | 74.29% | 88.57% | 74.05%–95.46% | 0.7987 |

## Grup Bazlı C2 Sonuçları — Test Tümü (n ≥ 30)

| Grup ID | Organ Sistemi | n | Top-1 | Top-5 | Top-5 %95 GA | MRR |
| --- | --- | ---: | ---: | ---: | --- | ---: |
| HP:0000707 | Abnormality of the nervous system | 1064 | 64.38% | 78.01% | 75.42%–80.39% | 0.7066 |
| HP:0000152 | Abnormality of head or neck | 454 | 59.91% | 70.70% | 66.36%–74.70% | 0.6536 |
| HP:0033127 | Abnormality of the musculoskeletal system | 428 | 63.55% | 74.07% | 69.71%–77.99% | 0.6884 |
| HP:0002664 | Neoplasm | 173 | 5.78% | 56.65% | 49.20%–63.81% | 0.2364 |
| HP:0001939 | Abnormality of metabolism/homeostasis | 160 | 85.62% | 93.12% | 88.11%–96.12% | 0.8964 |
| HP:0000119 | Abnormality of the genitourinary system | 158 | 30.38% | 46.20% | 38.61%–53.97% | 0.3714 |
| HP:0002715 | Abnormality of the immune system | 94 | 71.28% | 82.98% | 74.13%–89.24% | 0.7641 |
| HP:0001626 | Abnormality of the cardiovascular system | 80 | 50.00% | 78.75% | 68.58%–86.29% | 0.6504 |
| HP:0000478 | Abnormality of the eye | 68 | 33.82% | 64.71% | 52.84%–75.00% | 0.5026 |
| HP:0002086 | Abnormality of the respiratory system | 46 | 73.91% | 89.13% | 76.96%–95.27% | 0.7971 |
| HP:0001574 | Abnormality of the integument | 40 | 100.00% | 100.00% | 91.24%–100.00% | 1.0000 |
