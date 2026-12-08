# ML signal ranker

Trained 2026-12-08 on 2,856 closed trades (2019-03-11 to 2026-12-08) by `scripts/ranker.py`.

**Status: OFF**: the fixed order (mid, large, small caps) stays; the ranker is shown for information.

## Walk-forward test (each year scored by a model trained only on earlier years)

1,865 trades. AUC 0.553 (0.5 = coin toss). Average return per trade by score, lowest fifth to highest: +1.5%, +5.4%, +4.8%, +5.4%, +5.0%.

| ₹10L, 15 slots | Fixed order | ML order |
|---|---|---|
| Per year | 39.6% | 44.8% |
| 2022-2023 | 49.7% | 44.7% |
| 2024-2026 | 33.2% | 45.0% |
| Worst fall | -13.3% | -15.5% |

| Year | Trades | Top half | Bottom half |
|---|---|---|---|
| 2022 | 296 | +0.93% | -0.12% |
| 2023 | 526 | +12.50% | +9.80% |
| 2024 | 571 | +4.06% | +1.12% |
| 2025 | 209 | +6.18% | +0.98% |
| 2026 | 263 | +0.13% | +0.32% |

## Checks

- ✗ beats in first half
- ✓ beats in second half
- ✗ worst fall no more than 1 pt worse
- ✓ top half beat bottom half in 2/3 of years

## What it leans on (standardised weights; + = more likely to work)

- traded value (size/liquidity): -0.34
- distance above the 200-day average: -0.28
- speed of the leg: +0.25
- nearness to the 52-week high: +0.24
- size of the leg into the base: +0.23
- RSI(14): +0.16
- smallcap: -0.14
- distance above the 20-day average: -0.12
- trigger above the close: -0.11
- Nifty's last 20 days: +0.10

Tested 13 Nov 2026 and rejected: gradient-boosted trees (AUC 0.48-0.49, worse portfolios), the repeat/confluence counts (no gain). With 60 random orders the portfolio ranged 21-30% a year (median 25%), so a few points either way can be luck: the ranker must win in both halves, every week it retrains.
