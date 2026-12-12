# ML signal ranker

Trained 2026-12-12 on 2,569 closed trades (2019-03-13 to 2026-12-11) by `scripts/ranker.py`.

**Status: ON**: it decides which signals get a free slot first.

## Walk-forward test (each year scored by a model trained only on earlier years)

1,653 trades. AUC 0.554 (0.5 = coin toss). Average return per trade by score, lowest fifth to highest: +2.7%, +4.6%, +5.2%, +6.3%, +5.5%.

| ₹10L, 15 slots | Fixed order | ML order |
|---|---|---|
| Per year | 45.6% | 51.2% |
| 2022-2023 | 68.7% | 70.0% |
| 2024-2026 | 31.9% | 39.9% |
| Worst fall | -11.4% | -10.7% |

| Year | Trades | Top half | Bottom half |
|---|---|---|---|
| 2022 | 236 | +0.88% | -1.11% |
| 2023 | 463 | +14.47% | +10.53% |
| 2024 | 518 | +4.60% | +1.67% |
| 2025 | 170 | +5.59% | +0.55% |
| 2026 | 266 | +0.73% | +0.18% |

## Checks

- ✓ beats in first half
- ✓ beats in second half
- ✓ worst fall no more than 1 pt worse
- ✓ top half beat bottom half in 2/3 of years

## What it leans on (standardised weights; + = more likely to work)

- traded value (size/liquidity): -0.34
- distance above the 200-day average: -0.29
- speed of the leg: +0.26
- size of the leg into the base: +0.26
- nearness to the 52-week high: +0.24
- distance above the 20-day average: -0.17
- RSI(14): +0.17
- smallcap: -0.14
- trigger above the close: -0.10
- scanner Dip_Watch: -0.10

Tested 13 Nov 2026 and rejected: gradient-boosted trees (AUC 0.48-0.49, worse portfolios), the repeat/confluence counts (no gain). With 60 random orders the portfolio ranged 21-30% a year (median 25%), so a few points either way can be luck: the ranker must win in both halves, every week it retrains.
