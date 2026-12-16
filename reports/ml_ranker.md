# ML signal ranker

Trained 2026-12-16 on 2,383 closed trades (2019-03-13 to 2026-12-16) by `scripts/ranker.py`.

**Status: OFF**: the fixed order (mid, large, small caps) stays; the ranker is shown for information.

## Walk-forward test (each year scored by a model trained only on earlier years)

1,578 trades. AUC 0.522 (0.5 = coin toss). Average return per trade by score, lowest fifth to highest: +2.6%, +3.1%, +5.3%, +4.9%, +4.4%.

| ₹10L, 15 slots | Fixed order | ML order |
|---|---|---|
| Per year | 40.7% | 43.7% |
| 2022-2023 | 57.2% | 55.8% |
| 2024-2026 | 30.7% | 36.3% |
| Worst fall | -9.4% | -9.4% |

| Year | Trades | Top half | Bottom half |
|---|---|---|---|
| 2022 | 210 | +1.61% | +1.88% |
| 2023 | 413 | +9.43% | +8.77% |
| 2024 | 530 | +5.13% | +1.05% |
| 2025 | 162 | +6.93% | -0.46% |
| 2026 | 263 | +0.49% | +0.67% |

## Checks

- ✗ beats in first half
- ✓ beats in second half
- ✓ worst fall no more than 1 pt worse
- ✗ top half beat bottom half in 2/3 of years

## What it leans on (standardised weights; + = more likely to work)

- traded value (size/liquidity): -0.37
- distance above the 20-day average: -0.30
- speed of the leg: +0.28
- distance above the 200-day average: -0.28
- nearness to the 52-week high: +0.21
- size of the leg into the base: +0.18
- smallcap: -0.14
- daily range (ATR %): -0.12
- RSI(14): +0.11
- depth of the 30-day base: +0.10

Tested 13 Nov 2026 and rejected: gradient-boosted trees (AUC 0.48-0.49, worse portfolios), the repeat/confluence counts (no gain). With 60 random orders the portfolio ranged 21-30% a year (median 25%), so a few points either way can be luck: the ranker must win in both halves, every week it retrains.
