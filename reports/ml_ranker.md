# ML signal ranker

Trained 2026-12-07 on 2,318 closed trades (2019-03-06 to 2026-12-07) by `scripts/ranker.py`.

**Status: OFF**: the fixed order (mid, large, small caps) stays; the ranker is shown for information.

## Walk-forward test (each year scored by a model trained only on earlier years)

1,754 trades. AUC 0.515 (0.5 = coin toss). Average return per trade by score, lowest fifth to highest: +1.8%, +2.1%, +2.8%, +3.2%, +4.2%.

| ₹10L, 15 slots | Fixed order | ML order |
|---|---|---|
| Per year | 24.6% | 28.5% |
| 2022-2023 | 44.4% | 40.4% |
| 2024-2026 | 13.0% | 21.2% |
| Worst fall | -11.1% | -11.1% |

| Year | Trades | Top half | Bottom half |
|---|---|---|---|
| 2022 | 220 | +0.82% | -3.06% |
| 2023 | 441 | +9.89% | +8.72% |
| 2024 | 790 | +2.58% | +0.37% |
| 2025 | 128 | +3.30% | +1.45% |
| 2026 | 175 | -2.56% | -1.52% |

## Checks

- ✗ beats in first half
- ✓ beats in second half
- ✓ worst fall no more than 1 pt worse
- ✓ top half beat bottom half in 2/3 of years

## What it leans on (standardised weights; + = more likely to work)

- distance above the 200-day average: -0.25
- move on the signal day: +0.23
- size of the leg into the base: +0.16
- traded value (size/liquidity): -0.10
- smallcap: -0.10
- trigger above the close: +0.08
- last 60 days' return: +0.08
- market breadth (% above 40-day average): +0.07
- midcap: +0.07
- candle depth: -0.07

Tested 13 Nov 2026 and rejected: gradient-boosted trees (AUC 0.48-0.49, worse portfolios), the repeat/confluence counts (no gain). With 60 random orders the portfolio ranged 21-30% a year (median 25%), so a few points either way can be luck: the ranker must win in both halves, every week it retrains.
