# ML signal ranker

Trained 2026-12-19 on 2,392 closed trades (2019-03-13 to 2026-12-18) by `scripts/ranker.py`.

**Status: OFF**: the fixed order (mid, large, small caps) stays; the ranker is shown for information.

## Walk-forward test (each year scored by a model trained only on earlier years)

1,586 trades. AUC 0.521 (0.5 = coin toss). Average return per trade by score, lowest fifth to highest: +2.6%, +2.7%, +5.4%, +4.9%, +4.4%.

| ₹10L, 15 slots | Fixed order | ML order |
|---|---|---|
| Per year | 37.8% | 42.2% |
| 2022-2023 | 57.2% | 55.8% |
| 2024-2026 | 26.2% | 33.9% |
| Worst fall | -11.7% | -9.4% |

| Year | Trades | Top half | Bottom half |
|---|---|---|---|
| 2022 | 210 | +1.61% | +1.88% |
| 2023 | 413 | +9.65% | +8.54% |
| 2024 | 530 | +5.11% | +1.07% |
| 2025 | 162 | +6.66% | -0.19% |
| 2026 | 271 | +0.44% | -0.09% |

## Checks

- ✗ beats in first half
- ✓ beats in second half
- ✓ worst fall no more than 1 pt worse
- ✓ top half beat bottom half in 2/3 of years

## What it leans on (standardised weights; + = more likely to work)

- traded value (size/liquidity): -0.36
- distance above the 20-day average: -0.30
- distance above the 200-day average: -0.29
- speed of the leg: +0.28
- nearness to the 52-week high: +0.22
- size of the leg into the base: +0.19
- smallcap: -0.14
- RSI(14): +0.13
- daily range (ATR %): -0.12
- depth of the 30-day base: +0.10

Tested 13 Nov 2026 and rejected: gradient-boosted trees (AUC 0.48-0.49, worse portfolios), the repeat/confluence counts (no gain). With 60 random orders the portfolio ranged 21-30% a year (median 25%), so a few points either way can be luck: the ranker must win in both halves, every week it retrains.
