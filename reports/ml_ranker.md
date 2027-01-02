# ML signal ranker

Trained 2027-01-02 on 2,441 closed trades (2019-03-13 to 2027-01-01) by `scripts/ranker.py`.

**Status: OFF**: the fixed order (mid, large, small caps) stays; the ranker is shown for information.

## Walk-forward test (each year scored by a model trained only on earlier years)

1,635 trades. AUC 0.516 (0.5 = coin toss). Average return per trade by score, lowest fifth to highest: +2.5%, +2.8%, +5.1%, +4.7%, +3.9%.

| ₹10L, 15 slots | Fixed order | ML order |
|---|---|---|
| Per year | 38.6% | 43.4% |
| 2022-2023 | 56.4% | 55.0% |
| 2024-2026 | 28.0% | 36.3% |
| Worst fall | -9.4% | -9.4% |

| Year | Trades | Top half | Bottom half |
|---|---|---|---|
| 2022 | 208 | +1.54% | +1.92% |
| 2023 | 413 | +10.19% | +8.01% |
| 2024 | 529 | +5.22% | +0.94% |
| 2025 | 162 | +6.66% | -0.19% |
| 2026 | 323 | -0.77% | +0.68% |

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
- speed of the leg: +0.19
- RSI(14): +0.15
- smallcap: -0.14
- daily range (ATR %): -0.11
- midcap: +0.08

Tested 13 Nov 2026 and rejected: gradient-boosted trees (AUC 0.48-0.49, worse portfolios), the repeat/confluence counts (no gain). With 60 random orders the portfolio ranged 21-30% a year (median 25%), so a few points either way can be luck: the ranker must win in both halves, every week it retrains.
