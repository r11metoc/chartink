# ML signal ranker

Trained 2026-12-05 on 2,313 closed trades (2019-03-06 to 2026-12-04) by `scripts/ranker.py`.

**Status: OFF**: the fixed order (mid, large, small caps) stays; the ranker is shown for information.

## Walk-forward test (each year scored by a model trained only on earlier years)

1,752 trades. AUC 0.515 (0.5 = coin toss). Average return per trade by score, lowest fifth to highest: +0.1%, +1.7%, +4.5%, +4.1%, +3.9%.

| ₹10L, 15 slots | Fixed order | ML order |
|---|---|---|
| Per year | 24.7% | 28.9% |
| 2022-2023 | 44.4% | 40.9% |
| 2024-2026 | 13.1% | 21.4% |
| Worst fall | -11.1% | -11.1% |

| Year | Trades | Top half | Bottom half |
|---|---|---|---|
| 2022 | 220 | -0.49% | -1.76% |
| 2023 | 441 | +12.11% | +6.48% |
| 2024 | 790 | +2.30% | +0.65% |
| 2025 | 128 | +3.48% | +1.27% |
| 2026 | 173 | -2.92% | -1.18% |

## Checks

- ✗ beats in first half
- ✓ beats in second half
- ✓ worst fall no more than 1 pt worse
- ✓ top half beat bottom half in 2/3 of years

## What it leans on (standardised weights; + = more likely to work)

- move on the signal day: +0.20
- traded value (size/liquidity): -0.11
- distance above the 50-day average: -0.10
- smallcap: -0.10
- trigger above the close: +0.08
- distance above the 200-day average: -0.08
- midcap: +0.07
- candle depth: -0.07
- signal candle range: -0.06
- Nifty vs its 50-day average: +0.06

Tested 13 Nov 2026 and rejected: gradient-boosted trees (AUC 0.48-0.49, worse portfolios), the repeat/confluence counts (no gain). With 60 random orders the portfolio ranged 21-30% a year (median 25%), so a few points either way can be luck: the ranker must win in both halves, every week it retrains.
