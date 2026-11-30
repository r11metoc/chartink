# ML signal ranker

Trained 2026-11-30 on 2,290 closed trades (2019-03-06 to 2026-11-27) by `scripts/ranker.py`.

**Status: OFF**: the fixed order (mid, large, small caps) stays; the ranker is shown for information.

## Walk-forward test (each year scored by a model trained only on earlier years)

1,726 trades. AUC 0.519 (0.5 = coin toss). Average return per trade by score, lowest fifth to highest: +0.1%, +1.9%, +4.1%, +4.3%, +4.2%.

| ₹10L, 15 slots | Fixed order | ML order |
|---|---|---|
| Per year | 24.3% | 28.6% |
| 2022-2023 | 44.4% | 40.9% |
| 2024-2026 | 12.4% | 20.9% |
| Worst fall | -11.1% | -11.1% |

| Year | Trades | Top half | Bottom half |
|---|---|---|---|
| 2022 | 220 | -0.32% | -1.92% |
| 2023 | 441 | +11.93% | +6.67% |
| 2024 | 791 | +2.38% | +0.53% |
| 2025 | 128 | +3.48% | +1.27% |
| 2026 | 146 | -2.79% | -0.81% |

## Checks

- ✗ beats in first half
- ✓ beats in second half
- ✓ worst fall no more than 1 pt worse
- ✓ top half beat bottom half in 2/3 of years

## What it leans on (standardised weights; + = more likely to work)

- move on the signal day: +0.20
- traded value (size/liquidity): -0.11
- smallcap: -0.10
- distance above the 50-day average: -0.10
- distance above the 200-day average: -0.08
- midcap: +0.07
- candle depth: -0.06
- Nifty vs its 50-day average: +0.06
- trigger above the close: +0.06
- signal candle range: -0.06

Tested 13 Nov 2026 and rejected: gradient-boosted trees (AUC 0.48-0.49, worse portfolios), the repeat/confluence counts (no gain). With 60 random orders the portfolio ranged 21-30% a year (median 25%), so a few points either way can be luck: the ranker must win in both halves, every week it retrains.
