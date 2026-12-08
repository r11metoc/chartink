# If I had bought every scanner stock

Generated 2026-12-08 07:10 UTC by `scripts/stock_outcomes.py` from `data/backtest/*.csv` plus the bot's live triggers.

**Rule:** buy when price crosses the signal candle's high within 3 sessions (5 for `Wkly_upswing`), filled at the trigger or at the open on a gap-up; then hold. No stop, no target, no costs. **Short** = 2 weeks / 1 month, **Medium** = 3 / 6 months, **Long** = 1 / 2 years. **Beat Nifty 500** = share of buys that did better than the index over the same days. Recent buys only count for horizons that have fully passed.

Per-trade data: `data/model/stock_outcomes.csv`; per-stock: `data/model/stock_summary.csv`.

## All scanners at a glance

| Scanner | Signals | Bought | 1 month avg | 6 months avg | 1 year avg | 2 years avg | 1 year vs Nifty 500 |
|---|---|---|---|---|---|---|---|
| 63_30_daily | 1317 | 1055 | +4.7% | +16.1% | +28.4% | +67.3% | +17.1% |
| Bullish_Scanner | 815 | 706 | +6.2% | +29.1% | +50.1% | +71.7% | +29.2% |
| Dip_Watch | 859 | 760 | +6.5% | +37.0% | +60.3% | +71.7% | +44.1% |

## 63_30_daily

1317 signals (08 Mar 2019 to 08 Dec 2026): 1055 bought, 248 never crossed the trigger, 12 without Yahoo prices, 2 still pending.

| Term | Horizon | Trades | Up | Avg | Median | Avg best / worst | Nifty 500 avg | Beat Nifty 500 | Avg vs Nifty 500 |
|---|---|---|---|---|---|---|---|---|---|
| Short | 2 weeks | 1041 | 54% | +2.9% | +1.0% | +7.2% / -4.5% | +0.6% | 51% | +2.3% |
| Short | 1 month | 1009 | 57% | +4.7% | +2.6% | +12.2% / -6.4% | +1.2% | 53% | +3.5% |
| Medium | 3 months | 994 | 60% | +10.4% | +5.5% | +25.2% / -10.9% | +3.2% | 54% | +7.2% |
| Medium | 6 months | 968 | 61% | +16.1% | +8.4% | +38.1% / -14.5% | +5.9% | 55% | +10.2% |
| Long | 1 year | 928 | 61% | +28.4% | +13.7% | +61.4% / -19.3% | +11.3% | 52% | +17.1% |
| Long | 2 years | 811 | 70% | +67.3% | +28.3% | +116.9% / -22.7% | +27.6% | 52% | +39.6% |

### By market cap

| Marketcap | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| Unknown | 0 / – / – / – | 0 / – / – / – | 0 / – / – / – |
| Largecap | 278 / 60% / +2.8% / +1.6% | 267 / 63% / +13.8% / +8.3% | 255 / 67% / +27.6% / +16.6% |
| Midcap | 308 / 59% / +5.8% / +5.1% | 291 / 66% / +21.0% / +16.0% | 278 / 63% / +42.4% / +31.6% |
| Smallcap | 423 / 54% / +5.1% / +3.6% | 410 / 57% / +14.1% / +7.4% | 395 / 56% / +19.0% / +7.2% |

### By year bought

| Year | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| 2019 | 40 / 60% / +2.5% / +1.5% | 40 / 38% / -5.7% / +9.3% | 40 / 50% / +22.4% / +27.3% |
| 2020 | 45 / 56% / +3.7% / +0.5% | 45 / 67% / +15.8% / +1.0% | 45 / 82% / +52.3% / +16.1% |
| 2021 | 175 / 69% / +9.5% / +6.9% | 175 / 64% / +16.7% / +7.2% | 175 / 57% / +21.9% / +16.2% |
| 2022 | 146 / 48% / +1.7% / +3.4% | 146 / 58% / +13.5% / +13.4% | 146 / 61% / +34.1% / +27.1% |
| 2023 | 200 / 70% / +8.4% / +4.9% | 200 / 84% / +37.6% / +20.4% | 200 / 86% / +63.2% / +31.5% |
| 2024 | 234 / 51% / +2.5% / +2.2% | 234 / 51% / +7.5% / +5.2% | 234 / 45% / +2.5% / -0.6% |
| 2025 | 91 / 46% / +1.7% / +0.7% | 91 / 41% / +2.2% / +2.8% | 88 / 50% / +12.0% / +12.3% |
| 2026 | 78 / 51% / +1.5% / +2.3% | 37 / 70% / +19.4% / +19.3% | 0 / – / – / – |

### By sector (20+ buys)

| Sector | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| Aerospace & Defence | 25 / 56% / +4.5% / +5.2% | 23 / 96% / +66.5% / +60.3% | 22 / 95% / +106.3% / +93.5% |
| Auto | 94 / 59% / +3.7% / +2.0% | 87 / 70% / +18.7% / +10.2% | 83 / 70% / +36.6% / +22.1% |
| Bank | 31 / 58% / +3.4% / +2.2% | 27 / 81% / +21.5% / +15.6% | 25 / 76% / +28.8% / +15.3% |
| Building Materials | 42 / 67% / +7.4% / +5.7% | 42 / 50% / +1.3% / -4.3% | 42 / 52% / +9.6% / -1.9% |
| Chemicals | 92 / 59% / +5.1% / +3.6% | 90 / 58% / +12.0% / +5.3% | 88 / 59% / +20.0% / +10.2% |
| Consumer Discretionary | 45 / 51% / +5.7% / +4.9% | 44 / 52% / +12.3% / +7.9% | 43 / 47% / +38.0% / +23.1% |
| Energy | 34 / 62% / +2.8% / +2.7% | 31 / 45% / +5.5% / +2.3% | 30 / 37% / +4.2% / -3.2% |
| FMCG | 75 / 51% / +4.0% / +2.5% | 73 / 56% / +15.0% / +9.1% | 71 / 69% / +27.4% / +16.3% |
| Financials | 88 / 53% / +0.4% / -0.4% | 85 / 55% / +12.9% / +7.8% | 78 / 62% / +20.2% / +9.6% |
| Healthcare | 70 / 57% / +2.7% / +0.5% | 68 / 62% / +9.4% / +3.7% | 66 / 64% / +19.6% / +7.5% |
| I.T | 46 / 63% / +9.0% / +7.0% | 40 / 60% / +20.6% / +14.6% | 38 / 53% / +27.2% / +14.8% |
| Industrials | 85 / 61% / +4.8% / +4.1% | 85 / 65% / +20.7% / +15.2% | 80 / 66% / +42.1% / +28.8% |
| Metals & Mining | 59 / 66% / +11.6% / +10.6% | 55 / 67% / +21.4% / +17.1% | 51 / 69% / +30.9% / +22.1% |
| Miscellaneous | 25 / 56% / +3.6% / +0.1% | 24 / 54% / +15.7% / +7.7% | 22 / 50% / +22.3% / +11.2% |
| Realty | 56 / 41% / +2.5% / +2.0% | 54 / 56% / +18.4% / +13.1% | 53 / 53% / +29.9% / +21.0% |
| Services | 27 / 74% / +7.1% / +5.7% | 27 / 81% / +30.4% / +24.8% | 27 / 78% / +29.0% / +17.6% |
| Textiles | 29 / 62% / +3.6% / +4.3% | 29 / 48% / +4.3% / -0.7% | 29 / 41% / +5.6% / -4.8% |

**Best repeat stocks by average 1 year return** (at least 3 buys)

| Stock | Sector | Cap | Buys | Avg 1 month | Avg 6 months | Avg 1 year | Up after 1 year |
|---|---|---|---|---|---|---|---|
| ZENTEC | Aerospace & Defence | Midcap | 3 | +16.1% | +159.4% | +280.8% | 67% |
| ANUP | Industrials | Smallcap | 3 | +13.8% | +97.6% | +196.4% | 100% |
| GOKEX | Readymade Garments/Apparels | Midcap | 5 | +16.0% | +74.8% | +169.0% | 80% |
| GENUSPOWER | Consumer Discretionary | Midcap | 4 | +52.4% | +98.7% | +161.3% | 100% |
| TITAGARH | Industrials | Midcap | 4 | +11.5% | +54.7% | +154.3% | 100% |
| POWERMECH | Realty | Midcap | 3 | +7.4% | +40.7% | +143.3% | 67% |
| LUMAXTECH | Auto | Midcap | 4 | +34.8% | +85.0% | +135.1% | 100% |
| SHRIPISTON | Auto | Midcap | 3 | +8.3% | +31.4% | +132.3% | 100% |
| PKTEA | FMCG | Smallcap | 3 | -12.3% | +18.6% | +122.5% | 67% |
| ANDHRSUGAR | Chemicals | Smallcap | 3 | +9.1% | +61.4% | +111.7% | 100% |

**Worst repeat stocks by average 1 year return** (at least 3 buys)

| Stock | Sector | Cap | Buys | Avg 1 month | Avg 6 months | Avg 1 year | Up after 1 year |
|---|---|---|---|---|---|---|---|
| PAR | Healthcare | Smallcap | 3 | +4.9% | -5.4% | -59.5% | 0% |
| DBL | Realty | Midcap | 3 | -7.5% | -43.4% | -52.2% | 0% |
| GPIL | Metals & Mining | Midcap | 4 | +14.1% | +44.5% | -34.3% | 25% |
| RALLIS | Chemicals | Smallcap | 3 | +8.5% | -13.5% | -34.2% | 0% |
| VGUARD | Industrials | Midcap | 3 | -1.8% | -16.8% | -29.1% | 0% |
| PRAJIND | Industrials | Smallcap | 3 | +1.6% | -7.8% | -26.2% | 33% |
| SIEMENS | Industrials | Largecap | 3 | +2.1% | -28.6% | -21.2% | 0% |
| ICICIBANK | Bank | Largecap | 4 | +1.0% | +7.3% | -18.5% | 0% |
| JAMNAAUTO | Auto | Midcap | 5 | -4.1% | -16.2% | -17.9% | 0% |
| WELSPUNLIV | Textiles | Largecap | 3 | +4.8% | -13.5% | -17.7% | 0% |

**Biggest single winners after 1 year**

| Stock | Bought | Price | Return | Nifty 500 |
|---|---|---|---|---|
| WEL | 2023-07-31 | 25.69 | +519.3% | +35.2% |
| MAZDOCK | 2022-08-16 | 157.40 | +493.2% | +11.7% |
| KPIGREEN | 2023-04-20 | 111.00 | +443.1% | +41.3% |
| SCHNEIDER | 2023-05-12 | 193.90 | +372.8% | +38.8% |
| TITAGARH | 2022-07-07 | 119.05 | +350.9% | +23.0% |
| GOKEX | 2021-05-05 | 96.30 | +342.8% | +12.0% |
| HUDCO | 2023-05-04 | 54.10 | +332.2% | +35.4% |
| GOKEX | 2021-05-06 | 98.35 | +325.5% | +8.5% |
| IRCON | 2023-04-19 | 61.60 | +314.0% | +40.9% |
| ZENTEC | 2022-09-05 | 214.30 | +286.9% | +15.0% |

## Bullish_Scanner

815 signals (05 Apr 2019 to 08 Dec 2026): 706 bought, 93 never crossed the trigger, 15 without Yahoo prices, 1 still pending.

| Term | Horizon | Trades | Up | Avg | Median | Avg best / worst | Nifty 500 avg | Beat Nifty 500 | Avg vs Nifty 500 |
|---|---|---|---|---|---|---|---|---|---|
| Short | 2 weeks | 697 | 55% | +2.4% | +1.3% | +6.9% / -4.4% | +1.0% | 49% | +1.5% |
| Short | 1 month | 666 | 61% | +6.2% | +3.8% | +13.0% / -6.2% | +2.3% | 53% | +3.9% |
| Medium | 3 months | 637 | 66% | +17.4% | +11.2% | +30.6% / -10.5% | +6.3% | 56% | +11.2% |
| Medium | 6 months | 611 | 69% | +29.1% | +18.9% | +50.0% / -13.5% | +12.1% | 58% | +17.0% |
| Long | 1 year | 601 | 67% | +50.1% | +28.6% | +86.6% / -17.4% | +20.9% | 54% | +29.2% |
| Long | 2 years | 523 | 70% | +71.7% | +42.9% | +134.2% / -21.2% | +34.0% | 54% | +37.8% |

### By market cap

| Marketcap | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| Unknown | 2 / – / – / – | 0 / – / – / – | 0 / – / – / – |
| Largecap | 281 / 62% / +5.7% / +3.0% | 262 / 70% / +30.2% / +17.3% | 260 / 71% / +52.0% / +30.2% |
| Midcap | 179 / 65% / +7.4% / +5.3% | 164 / 73% / +28.9% / +15.8% | 161 / 72% / +56.0% / +33.7% |
| Smallcap | 204 / 55% / +5.8% / +4.0% | 185 / 63% / +27.6% / +17.5% | 180 / 56% / +42.0% / +23.5% |

### By year bought

| Year | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| 2019 | 8 / – / – / – | 8 / – / – / – | 8 / – / – / – |
| 2020 | 144 / 71% / +7.8% / +2.3% | 144 / 88% / +44.7% / +18.0% | 144 / 90% / +90.9% / +42.5% |
| 2021 | 144 / 60% / +7.4% / +4.8% | 144 / 67% / +30.1% / +20.6% | 144 / 56% / +26.7% / +17.7% |
| 2022 | 43 / 40% / -2.2% / +0.0% | 43 / 42% / -0.5% / +2.8% | 43 / 56% / +25.5% / +17.3% |
| 2023 | 117 / 66% / +7.9% / +5.0% | 117 / 74% / +38.6% / +20.7% | 117 / 78% / +74.9% / +42.7% |
| 2024 | 82 / 52% / +4.1% / +4.0% | 82 / 55% / +12.9% / +7.7% | 82 / 48% / +8.9% / +4.6% |
| 2025 | 67 / 61% / +5.2% / +4.3% | 67 / 58% / +20.9% / +22.9% | 63 / 54% / +40.1% / +42.4% |
| 2026 | 61 / 57% / +7.0% / +6.4% | 6 / – / – / – | 0 / – / – / – |

### By sector (20+ buys)

| Sector | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| Auto | 39 / 56% / +10.9% / +8.2% | 38 / 66% / +39.2% / +23.6% | 36 / 58% / +36.5% / +10.6% |
| Building Materials | 30 / 63% / +7.0% / +2.4% | 30 / 67% / +35.1% / +20.8% | 30 / 63% / +51.8% / +27.8% |
| Chemicals | 35 / 66% / +4.3% / +1.9% | 32 / 72% / +20.3% / +7.7% | 32 / 72% / +53.2% / +26.9% |
| Consumer Discretionary | 37 / 73% / +10.2% / +8.9% | 35 / 71% / +26.7% / +19.8% | 35 / 51% / +61.9% / +47.6% |
| Financials | 60 / 53% / +3.0% / +1.8% | 60 / 62% / +13.7% / +6.0% | 59 / 64% / +26.9% / +13.6% |
| Healthcare | 33 / 67% / +7.1% / +4.3% | 28 / 61% / +19.0% / +3.9% | 27 / 67% / +35.8% / +12.6% |
| I.T | 78 / 68% / +4.5% / +1.6% | 77 / 66% / +26.8% / +13.3% | 76 / 63% / +48.0% / +25.1% |
| Industrials | 75 / 60% / +8.6% / +7.3% | 58 / 78% / +43.2% / +31.6% | 58 / 76% / +83.6% / +62.9% |
| Metals & Mining | 53 / 70% / +8.3% / +5.5% | 53 / 72% / +37.4% / +25.8% | 52 / 63% / +45.2% / +24.7% |
| Realty | 49 / 53% / +2.1% / +0.1% | 49 / 69% / +24.5% / +13.2% | 49 / 67% / +48.9% / +30.4% |
| Textiles | 27 / 59% / +1.3% / -0.5% | 23 / 87% / +36.9% / +26.2% | 20 / 85% / +87.2% / +67.2% |

**Best repeat stocks by average 1 year return** (at least 3 buys)

| Stock | Sector | Cap | Buys | Avg 1 month | Avg 6 months | Avg 1 year | Up after 1 year |
|---|---|---|---|---|---|---|---|
| ATGL | Energy | Largecap | 3 | +30.9% | +120.3% | +394.9% | 100% |
| APLAPOLLO | Industrials | Largecap | 4 | +25.1% | +97.6% | +185.2% | 100% |
| SBC | Textiles | Smallcap | 9 | +8.0% | +42.9% | +184.1% | 56% |
| TATAELXSI | I.T | Largecap | 3 | +9.7% | +59.2% | +175.0% | 100% |
| MAHASTEEL | Metals & Mining | Smallcap | 5 | +34.1% | +117.1% | +159.2% | 100% |
| GVT&D | Industrials | Largecap | 3 | +9.0% | +96.6% | +147.1% | 100% |
| ANANTRAJ | Realty | Midcap | 9 | +2.5% | +53.2% | +139.3% | 89% |
| APARINDS | Industrials | Largecap | 8 | +6.6% | +45.3% | +122.0% | 100% |
| TFCILTD | Financials | Midcap | 3 | +13.6% | +5.7% | +117.4% | 33% |
| DIXON | Consumer Discretionary | Largecap | 9 | +8.5% | +42.6% | +110.6% | 78% |

**Worst repeat stocks by average 1 year return** (at least 3 buys)

| Stock | Sector | Cap | Buys | Avg 1 month | Avg 6 months | Avg 1 year | Up after 1 year |
|---|---|---|---|---|---|---|---|
| GLAND | Healthcare | Largecap | 3 | -2.9% | -9.8% | -24.8% | 0% |
| TATASTEEL | Metals & Mining | Largecap | 4 | +10.2% | -11.5% | -22.5% | 0% |
| SIRCA | Building Materials | Smallcap | 3 | -4.0% | -19.9% | -22.2% | 0% |
| BSOFT | I.T | Midcap | 5 | +2.8% | -9.0% | -17.8% | 20% |
| AIIL | Financials | Largecap | 5 | -3.0% | -23.5% | -15.4% | 0% |
| HEROMOTOCO | Auto | Largecap | 3 | -10.6% | -14.0% | -11.5% | 0% |
| AUROPHARMA | Healthcare | Largecap | 3 | -2.3% | +6.9% | -10.4% | 33% |
| HINDALCO | Metals & Mining | Largecap | 3 | +5.3% | +19.6% | -10.3% | 0% |
| ANGELONE | Financials | Largecap | 4 | -0.8% | -7.4% | -6.9% | 25% |
| COFORGE | I.T | Largecap | 4 | -3.1% | -2.1% | -4.3% | 25% |

**Biggest single winners after 1 year**

| Stock | Bought | Price | Return | Nifty 500 |
|---|---|---|---|---|
| SKYGOLD | 2023-09-26 | 31.75 | +801.8% | +36.1% |
| ATGL | 2020-08-25 | 174.10 | +694.6% | +51.6% |
| ASAL | 2021-10-06 | 68.35 | +487.0% | -3.0% |
| BALAMINES | 2020-06-17 | 444.85 | +479.0% | +64.2% |
| EVEREADY | 2020-06-05 | 73.35 | +366.6% | +64.9% |
| GVT&D | 2023-12-14 | 459.00 | +358.6% | +19.5% |
| ATGL | 2021-02-03 | 406.95 | +333.7% | +24.6% |
| APLAPOLLO | 2020-07-21 | 187.49 | +332.7% | +52.3% |
| TATAELXSI | 2020-06-11 | 906.00 | +320.5% | +63.4% |
| INDOTECH | 2023-12-19 | 663.70 | +316.6% | +16.7% |

## Dip_Watch

859 signals (16 May 2019 to 04 Dec 2026): 760 bought, 95 never crossed the trigger, 3 without Yahoo prices, 1 still pending.

| Term | Horizon | Trades | Up | Avg | Median | Avg best / worst | Nifty 500 avg | Beat Nifty 500 | Avg vs Nifty 500 |
|---|---|---|---|---|---|---|---|---|---|
| Short | 2 weeks | 759 | 57% | +3.5% | +2.6% | +9.0% / -5.1% | +0.7% | 55% | +2.8% |
| Short | 1 month | 753 | 58% | +6.5% | +3.5% | +15.3% / -7.3% | +1.8% | 54% | +4.7% |
| Medium | 3 months | 713 | 64% | +19.9% | +10.3% | +36.2% / -11.7% | +5.7% | 55% | +14.2% |
| Medium | 6 months | 682 | 69% | +37.0% | +23.6% | +63.6% / -15.0% | +10.7% | 64% | +26.3% |
| Long | 1 year | 676 | 66% | +60.3% | +31.4% | +110.1% / -19.2% | +16.2% | 58% | +44.1% |
| Long | 2 years | 635 | 67% | +71.7% | +34.1% | +155.1% / -24.0% | +25.7% | 55% | +46.1% |

### By market cap

| Marketcap | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| Largecap | 163 / 58% / +7.4% / +4.8% | 151 / 73% / +37.9% / +25.9% | 151 / 73% / +80.9% / +62.0% |
| Midcap | 213 / 56% / +5.0% / +2.9% | 190 / 73% / +39.8% / +28.3% | 188 / 70% / +62.6% / +44.7% |
| Smallcap | 377 / 58% / +7.1% / +5.7% | 341 / 65% / +35.2% / +25.4% | 337 / 61% / +49.8% / +35.7% |

### By year bought

| Year | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| 2019 | 5 / – / – / – | 5 / – / – / – | 5 / – / – / – |
| 2020 | 78 / 69% / +8.5% / +3.6% | 78 / 90% / +69.4% / +44.3% | 78 / 92% / +121.4% / +74.8% |
| 2021 | 214 / 56% / +7.5% / +4.9% | 214 / 73% / +44.6% / +35.4% | 214 / 67% / +54.2% / +45.0% |
| 2022 | 47 / 40% / -1.4% / +0.4% | 47 / 68% / +20.9% / +22.5% | 47 / 77% / +68.5% / +58.3% |
| 2023 | 129 / 74% / +11.0% / +7.9% | 129 / 84% / +52.4% / +33.4% | 129 / 84% / +101.7% / +70.1% |
| 2024 | 178 / 57% / +6.2% / +5.1% | 178 / 49% / +14.3% / +8.7% | 178 / 43% / +15.1% / +10.5% |
| 2025 | 26 / 42% / +0.5% / +0.3% | 26 / 46% / +3.5% / +2.7% | 25 / 44% / +35.6% / +34.5% |
| 2026 | 76 / 42% / +2.9% / +3.9% | 5 / – / – / – | 0 / – / – / – |

### By sector (20+ buys)

| Sector | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| Auto | 34 / 59% / +8.7% / +6.4% | 31 / 71% / +48.8% / +35.2% | 31 / 71% / +51.6% / +33.0% |
| Chemicals | 34 / 65% / +9.4% / +7.8% | 29 / 83% / +32.8% / +21.7% | 28 / 89% / +51.9% / +34.8% |
| Consumer Discretionary | 54 / 50% / +2.9% / +2.1% | 49 / 65% / +25.7% / +16.2% | 48 / 56% / +41.7% / +28.1% |
| Energy | 23 / 39% / +1.4% / -0.9% | 20 / 85% / +44.3% / +32.0% | 20 / 75% / +79.3% / +60.9% |
| FMCG | 25 / 48% / +0.2% / -0.7% | 24 / 58% / +21.5% / +11.3% | 24 / 67% / +55.7% / +34.1% |
| Financials | 52 / 62% / +10.5% / +7.8% | 49 / 69% / +28.5% / +18.7% | 49 / 59% / +34.7% / +21.7% |
| Healthcare | 35 / 37% / +0.2% / -0.8% | 30 / 47% / +7.9% / -3.5% | 28 / 43% / +20.6% / -0.9% |
| I.T | 73 / 66% / +6.3% / +3.6% | 68 / 74% / +53.4% / +39.1% | 68 / 75% / +78.8% / +54.7% |
| Industrials | 119 / 60% / +8.8% / +7.0% | 100 / 73% / +46.5% / +36.5% | 100 / 75% / +95.7% / +78.3% |
| Metals & Mining | 70 / 56% / +6.3% / +4.1% | 68 / 66% / +27.2% / +16.0% | 66 / 58% / +49.4% / +35.7% |
| Realty | 66 / 62% / +6.4% / +4.9% | 65 / 55% / +21.1% / +12.6% | 65 / 57% / +34.2% / +23.0% |
| Textiles | 38 / 66% / +8.3% / +7.7% | 36 / 83% / +78.4% / +68.2% | 36 / 72% / +76.4% / +67.9% |

**Best repeat stocks by average 1 year return** (at least 3 buys)

| Stock | Sector | Cap | Buys | Avg 1 month | Avg 6 months | Avg 1 year | Up after 1 year |
|---|---|---|---|---|---|---|---|
| INDOTECH | Industrials | Smallcap | 6 | +5.1% | +204.3% | +390.2% | 33% |
| ELECTHERM | Metals & Mining | Smallcap | 3 | +58.3% | +222.7% | +311.4% | 100% |
| GVT&D | Industrials | Largecap | 9 | +15.1% | +124.9% | +259.8% | 100% |
| E2E | I.T | Midcap | 4 | -2.4% | +164.1% | +226.7% | 75% |
| ATGL | Energy | Largecap | 3 | +18.6% | +63.8% | +215.7% | 67% |
| ADANIENT | Services | Largecap | 4 | +29.7% | +140.8% | +195.3% | 100% |
| SAREGAMA | Media | Midcap | 8 | +10.4% | +82.8% | +185.9% | 62% |
| TATAELXSI | I.T | Largecap | 4 | +12.6% | +80.1% | +184.9% | 100% |
| APARINDS | Industrials | Largecap | 5 | +0.6% | +62.1% | +183.9% | 100% |
| TITAGARH | Industrials | Midcap | 3 | +13.8% | +73.0% | +181.2% | 100% |

**Worst repeat stocks by average 1 year return** (at least 3 buys)

| Stock | Sector | Cap | Buys | Avg 1 month | Avg 6 months | Avg 1 year | Up after 1 year |
|---|---|---|---|---|---|---|---|
| VIPULLTD | Realty | Smallcap | 3 | +6.7% | -39.9% | -73.9% | 0% |
| MAHASTEEL | Metals & Mining | Smallcap | 3 | -6.7% | -31.7% | -52.8% | 0% |
| SAIL | Metals & Mining | Largecap | 3 | -13.1% | -24.4% | -47.2% | 0% |
| CPCAP | Financials | Smallcap | 3 | +0.3% | -22.9% | -41.2% | 33% |
| KIRLOSENG | Industrials | Largecap | 3 | -12.0% | -26.1% | -38.2% | 0% |
| SHRADHA | Realty | Smallcap | 4 | +20.7% | -17.5% | -36.0% | 0% |
| OMAXAUTO | Auto | Smallcap | 3 | +5.9% | -12.6% | -35.2% | 0% |
| BCONCEPTS | Consumer Discretionary | Smallcap | 3 | -6.0% | -6.7% | -31.7% | 33% |
| AYMSYNTEX | Textiles | Smallcap | 3 | -1.5% | -0.3% | -29.6% | 0% |
| PIGL | Industrials | Smallcap | 3 | +27.4% | -28.6% | -29.1% | 0% |

**Biggest single winners after 1 year**

| Stock | Bought | Price | Return | Nifty 500 |
|---|---|---|---|---|
| SAREGAMA | 2020-09-16 | 54.33 | +589.5% | +56.6% |
| SAREGAMA | 2020-10-28 | 61.24 | +586.7% | +56.8% |
| GVT&D | 2023-08-07 | 265.00 | +582.2% | +37.8% |
| CUPID | 2025-11-10 | 54.00 | +577.5% | +1.3% |
| GVT&D | 2023-07-17 | 242.00 | +550.5% | +39.5% |
| ELECTHERM | 2023-11-15 | 145.45 | +539.8% | +30.3% |
| ASAL | 2021-10-06 | 68.35 | +487.0% | -3.0% |
| E2E | 2024-01-02 | 72.53 | +472.7% | +12.2% |
| INDOTECH | 2023-11-08 | 546.50 | +409.0% | +28.0% |
| TITAGARH | 2022-12-21 | 211.80 | +392.7% | +23.6% |

## If I had bought on the alerts

Every buy alert from 2019-05-17 (when all three scanners have backtest data) to 2026-12-08, starting with ₹10L: each buy is 1/15 of the portfolio's value at the time (profits reinvested), at most 15 open, first come first served, one position per stock, after costs.

| Scanner | Trades | Win rate | Avg | Avg win / loss | Avg days |
|---|---|---|---|---|---|
| 63_30_daily | 1258 | 45% | +5.10% | +19.6% / -6.6% | 26 |
| Bullish_Scanner | 754 | 44% | +7.89% | +26.6% / -7.1% | 27 |
| Dip_Watch | 838 | 41% | +9.23% | +32.8% / -7.4% | 26 |
| All | 2850 | 44% | +7.05% | +25.2% / -7.0% | 26 |

| | Alerts portfolio | Nifty 500 |
|---|---|---|
| ₹10L became | ₹166.2L | ₹26.1L |
| Yearly growth (CAGR) | 45.0% | 13.5% |
| Worst fall from a peak | -13.3% | -38.3% |
| Trades taken / skipped (no free slot) | 838 / 2006 | |
| Win rate of trades taken | 46% | |

| Year | Alerts portfolio | Nifty 500 |
|---|---|---|
| 2019 | -0.6% | +5.8% |
| 2020 | +24.3% | +16.7% |
| 2021 | +141.8% | +30.2% |
| 2022 | +32.3% | +3.0% |
| 2023 | +68.5% | +25.8% |
| 2024 | +66.4% | +15.2% |
| 2025 | +26.0% | +6.7% |
| 2026 | +19.0% | +2.0% |

Open positions are counted at cost until sold. The current year is year-to-date.

## Breakout rule (the live alert rule)

Buy at the next open after the signal candle (Monday's open after a weekly signal). Sell at the next open after a close below the 30-day EMA, a 15% stop, at the next open if not +3% after 15 sessions, or after 250 sessions. Wkly_upswing only when daily ATR(14) is under 4% of the close. Filter: . 0.25% costs.

| Group | Trades | Win rate | Avg | Avg win / loss | Average / stop / time | Avg days | ₹ on ₹1L a trade |
|---|---|---|---|---|---|---|---|
| 63_30_daily | 1263 | 44% | +5.05% | +19.6% / -6.6% | 80% / 3% / 0% | 26 | 6,384,350 |
| Bullish_Scanner | 757 | 44% | +7.84% | +26.6% / -7.0% | 82% / 3% / 0% | 27 | 5,938,250 |
| Dip_Watch | 838 | 41% | +9.23% | +32.8% / -7.4% | 86% / 3% / 0% | 26 | 7,734,890 |
| Largecap | 853 | 44% | +6.04% | +21.4% / -6.0% | 80% / 1% / 0% | 27 | 5,149,160 |
| Midcap | 810 | 46% | +7.85% | +25.4% / -7.0% | 81% / 3% / 0% | 28 | 6,357,660 |
| Smallcap | 1186 | 42% | +7.26% | +28.0% / -7.6% | 85% / 4% / 0% | 25 | 8,606,150 |
| **All** | 2858 | 44% | +7.02% | +25.2% / -7.0% | 82% / 3% / 0% | 26 | 20,057,490 |

## Reading this

- Average vs median: a high average with a low median means a few big winners carry the result; most buys did worse than the average.
- Compare with the Nifty 500 column: a scanner adds value only when its picks beat the index.
- Stocks Yahoo no longer lists (delisted, renamed) are missing, which flatters long-term results a little (survivorship bias).
- No costs, taxes or stop-loss are included; real results will be lower, and holding with no stop means sitting through every drawdown shown in 'Avg best / worst'.
