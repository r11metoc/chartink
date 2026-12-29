# ML signal ranker

Trained 2026-12-29 on 2,430 closed trades (2019-03-13 to 2026-12-29) by `scripts/ranker.py`.

**Status: OFF**: the fixed order (mid, large, small caps) stays; the ranker is shown for information.

## Walk-forward test (each year scored by a model trained only on earlier years)

1,624 trades. AUC 0.517 (0.5 = coin toss). Average return per trade by score, lowest fifth to highest: +2.6%, +2.9%, +5.2%, +4.8%, +4.0%.

| ₹10L, 15 slots | Fixed order | ML order |
|---|---|---|
| Per year | 38.5% | 43.5% |
| 2022-2023 | 56.4% | 55.0% |
| 2024-2026 | 27.9% | 36.4% |
| Worst fall | -9.4% | -9.4% |

| Year | Trades | Top half | Bottom half |
|---|---|---|---|
| 2022 | 208 | +1.54% | +1.92% |
| 2023 | 413 | +10.19% | +8.01% |
| 2024 | 529 | +5.22% | +0.94% |
| 2025 | 162 | +6.66% | -0.19% |
| 2026 | 312 | -0.60% | +0.82% |

## Checks

- ✗ beats in first half
- ✓ beats in second half
- ✓ worst fall no more than 1 pt worse
- ✗ top half beat bottom half in 2/3 of years

## What it leans on (standardised weights; + = more likely to work)

- traded value (size/liquidity): -0.35
- distance above the 200-day average: -0.32
- distance above the 20-day average: -0.29
- nearness to the 52-week high: +0.22
- size of the leg into the base: +0.20
- speed of the leg: +0.20
- RSI(14): +0.15
- smallcap: -0.14
- daily range (ATR %): -0.11
- range of the last 5 days: +0.09

Tested 13 Nov 2026 and rejected: gradient-boosted trees (AUC 0.48-0.49, worse portfolios), the repeat/confluence counts (no gain). With 60 random orders the portfolio ranged 21-30% a year (median 25%), so a few points either way can be luck: the ranker must win in both halves, every week it retrains.
