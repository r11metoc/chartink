# ML signal ranker

Trained 2026-12-13 on 2,867 closed trades (2019-03-13 to 2026-12-11) by `scripts/ranker.py`.

**Status: OFF**: the fixed order (mid, large, small caps) stays; the ranker is shown for information.

## Walk-forward test (each year scored by a model trained only on earlier years)

2,479 trades. AUC 0.523 (0.5 = coin toss). Average return per trade by score, lowest fifth to highest: +6.0%, +6.7%, +6.4%, +5.6%, +8.3%.

| ₹10L, 15 slots | Fixed order | ML order |
|---|---|---|
| Per year | 64.5% | 67.6% |
| 2021-2023 | 99.7% | 91.0% |
| 2024-2026 | 35.3% | 47.1% |
| Worst fall | -9.9% | -11.0% |

| Year | Trades | Top half | Bottom half |
|---|---|---|---|
| 2021 | 594 | +16.78% | +8.73% |
| 2022 | 266 | +1.73% | -0.24% |
| 2023 | 505 | +13.09% | +11.11% |
| 2024 | 632 | +3.73% | +1.81% |
| 2025 | 193 | +4.05% | +0.20% |
| 2026 | 289 | -0.01% | +1.87% |

## Checks

- ✗ beats in first half
- ✓ beats in second half
- ✗ worst fall no more than 1 pt worse
- ✓ top half beat bottom half in 2/3 of years

## What it leans on (standardised weights; + = more likely to work)

- distance above the 200-day average: -0.34
- traded value (size/liquidity): -0.29
- size of the leg into the base: +0.28
- speed of the leg: +0.27
- nearness to the 52-week high: +0.24
- scanner Dip_Watch: -0.18
- RSI(14): +0.15
- trigger above the close: -0.15
- distance above the 20-day average: -0.15
- smallcap: -0.13

Tested 13 Nov 2026 and rejected: gradient-boosted trees (AUC 0.48-0.49, worse portfolios), the repeat/confluence counts (no gain). With 60 random orders the portfolio ranged 21-30% a year (median 25%), so a few points either way can be luck: the ranker must win in both halves, every week it retrains.
