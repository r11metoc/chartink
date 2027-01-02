# If I had bought every scanner stock

Generated 2027-01-02 10:33 UTC by `scripts/stock_outcomes.py` from `data/backtest/*.csv` plus the bot's live triggers.

**Rule:** buy when price crosses the signal candle's high within 3 sessions (5 for `Wkly_upswing`), filled at the trigger or at the open on a gap-up; then hold. No stop, no target, no costs. **Short** = 2 weeks / 1 month, **Medium** = 3 / 6 months, **Long** = 1 / 2 years. **Beat Nifty 500** = share of buys that did better than the index over the same days. Recent buys only count for horizons that have fully passed.

Per-trade data: `data/model/stock_outcomes.csv`; per-stock: `data/model/stock_summary.csv`.

## All scanners at a glance

| Scanner | Signals | Bought | 1 month avg | 6 months avg | 1 year avg | 2 years avg | 1 year vs Nifty 500 |
|---|---|---|---|---|---|---|---|
| 6330 | 16 | 12 | – | – | – | – | – |
| 6330_BO | 298 | 246 | +3.1% | +12.2% | +16.6% | +42.3% | +7.0% |
| 63_30_daily | 1032 | 825 | +4.9% | +16.9% | +30.0% | +67.0% | +18.8% |
| Bullish_Scanner | 845 | 728 | +5.8% | +29.2% | +50.5% | +69.8% | +29.7% |
| Dip_Watch | 863 | 763 | +6.4% | +37.0% | +60.3% | +70.4% | +44.1% |
| U_Reclaim | 13 | 5 | – | – | – | – | – |

## 6330

16 signals (14 Dec 2026 to 16 Dec 2026): 12 bought, 4 never crossed the trigger, 0 without Yahoo prices, 0 still pending.

| Term | Horizon | Trades | Up | Avg | Median | Avg best / worst | Nifty 500 avg | Beat Nifty 500 | Avg vs Nifty 500 |
|---|---|---|---|---|---|---|---|---|---|
| Short | 2 weeks | 12 | 33% | -6.2% | -7.1% | +4.6% / -7.7% | -2.5% | 33% | -3.7% |

### By market cap

| Marketcap | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| Unknown | 0 / – / – / – | 0 / – / – / – | 0 / – / – / – |
| Midcap | 0 / – / – / – | 0 / – / – / – | 0 / – / – / – |
| Smallcap | 0 / – / – / – | 0 / – / – / – | 0 / – / – / – |

### By year bought

| Year | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| 2026 | 0 / – / – / – | 0 / – / – / – | 0 / – / – / – |

### By sector (20+ buys)

| Sector | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|

## 6330_BO

298 signals (01 Apr 2019 to 01 Dec 2026): 246 bought, 52 never crossed the trigger, 0 without Yahoo prices, 0 still pending.

| Term | Horizon | Trades | Up | Avg | Median | Avg best / worst | Nifty 500 avg | Beat Nifty 500 | Avg vs Nifty 500 |
|---|---|---|---|---|---|---|---|---|---|
| Short | 2 weeks | 246 | 55% | +2.0% | +0.7% | +6.7% / -4.2% | +0.9% | 50% | +1.1% |
| Short | 1 month | 245 | 53% | +3.1% | +1.8% | +11.1% / -6.3% | +1.4% | 49% | +1.8% |
| Medium | 3 months | 239 | 59% | +8.2% | +5.4% | +23.9% / -11.4% | +3.5% | 52% | +4.7% |
| Medium | 6 months | 232 | 58% | +12.2% | +6.8% | +34.7% / -15.8% | +5.2% | 53% | +7.1% |
| Long | 1 year | 226 | 57% | +16.6% | +6.3% | +50.5% / -22.2% | +9.6% | 50% | +7.0% |
| Long | 2 years | 204 | 62% | +42.3% | +28.0% | +92.6% / -27.3% | +22.7% | 51% | +19.6% |

### By market cap

| Marketcap | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| Largecap | 80 / 61% / +3.4% / +2.5% | 76 / 51% / +9.4% / +7.5% | 73 / 59% / +16.7% / +9.4% |
| Midcap | 62 / 60% / +5.3% / +3.7% | 58 / 64% / +14.8% / +10.4% | 56 / 52% / +15.0% / +5.7% |
| Smallcap | 103 / 43% / +1.6% / +0.1% | 98 / 60% / +12.9% / +4.7% | 97 / 58% / +17.5% / +6.0% |

### By year bought

| Year | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| 2019 | 13 / 77% / +4.8% / +5.2% | 13 / 38% / -3.8% / +10.2% | 13 / 54% / +7.7% / +6.7% |
| 2020 | 8 / – / – / – | 8 / – / – / – | 8 / – / – / – |
| 2021 | 31 / 55% / +3.2% / -0.4% | 31 / 52% / +12.6% / +1.2% | 31 / 61% / +33.2% / +22.3% |
| 2022 | 26 / 62% / +5.7% / +6.3% | 26 / 50% / +2.7% / +4.0% | 26 / 50% / +13.3% / +8.1% |
| 2023 | 31 / 61% / +4.3% / +1.0% | 31 / 87% / +26.9% / +9.1% | 31 / 74% / +42.0% / +9.6% |
| 2024 | 97 / 45% / +2.4% / +1.2% | 97 / 57% / +11.5% / +7.3% | 97 / 53% / +6.4% / +2.2% |
| 2025 | 21 / 48% / +1.2% / -0.1% | 21 / 48% / +6.5% / +6.9% | 20 / 40% / +4.3% / +4.7% |
| 2026 | 18 / 61% / +4.1% / +4.9% | 5 / – / – / – | 0 / – / – / – |

### By sector (20+ buys)

| Sector | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| Chemicals | 22 / 73% / +7.6% / +4.4% | 22 / 55% / +10.8% / +3.2% | 21 / 62% / +12.2% / -0.8% |

**Best repeat stocks by average 1 year return** (at least 3 buys)

| Stock | Sector | Cap | Buys | Avg 1 month | Avg 6 months | Avg 1 year | Up after 1 year |
|---|---|---|---|---|---|---|---|
| VISACHROME | Metals & Mining | Smallcap | 3 | -18.2% | +21.9% | +121.1% | 100% |
| INOXINDIA | Industrials | Largecap | 3 | -4.0% | -4.9% | +69.2% | 67% |
| ANTELOPUS | Energy | Smallcap | 3 | +18.2% | +19.0% | +51.1% | 100% |
| DGCONTENT | Media | Smallcap | 3 | -14.6% | +60.4% | +43.9% | 100% |
| INDOSTAR | Financials | Smallcap | 3 | -9.2% | +24.0% | +34.6% | 100% |
| PRECWIRE | Metals & Mining | Midcap | 3 | -2.7% | +5.2% | +14.5% | 100% |
| AUBANK | Bank | Largecap | 3 | +7.5% | -22.1% | +9.8% | 100% |
| HINDALCO | Metals & Mining | Largecap | 3 | +1.2% | -14.7% | +1.4% | 67% |
| RKFORGE | Castings, Forgings & Fasteners | Midcap | 3 | +5.5% | +5.9% | -21.9% | 0% |
| SANDESH | Media | Smallcap | 3 | +2.7% | +5.6% | -25.2% | 0% |

**Worst repeat stocks by average 1 year return** (at least 3 buys)

| Stock | Sector | Cap | Buys | Avg 1 month | Avg 6 months | Avg 1 year | Up after 1 year |
|---|---|---|---|---|---|---|---|
| GPIL | Metals & Mining | Midcap | 4 | +19.9% | +52.2% | -31.7% | 25% |
| SANDESH | Media | Smallcap | 3 | +2.7% | +5.6% | -25.2% | 0% |
| RKFORGE | Castings, Forgings & Fasteners | Midcap | 3 | +5.5% | +5.9% | -21.9% | 0% |
| HINDALCO | Metals & Mining | Largecap | 3 | +1.2% | -14.7% | +1.4% | 67% |
| AUBANK | Bank | Largecap | 3 | +7.5% | -22.1% | +9.8% | 100% |
| PRECWIRE | Metals & Mining | Midcap | 3 | -2.7% | +5.2% | +14.5% | 100% |
| INDOSTAR | Financials | Smallcap | 3 | -9.2% | +24.0% | +34.6% | 100% |
| DGCONTENT | Media | Smallcap | 3 | -14.6% | +60.4% | +43.9% | 100% |
| ANTELOPUS | Energy | Smallcap | 3 | +18.2% | +19.0% | +51.1% | 100% |
| INOXINDIA | Industrials | Largecap | 3 | -4.0% | -4.9% | +69.2% | 67% |

**Biggest single winners after 1 year**

| Stock | Bought | Price | Return | Nifty 500 |
|---|---|---|---|---|
| DWARKESH | 2021-04-16 | 35.00 | +300.0% | +21.7% |
| KESORAMIND | 2023-04-20 | 64.95 | +179.1% | +41.3% |
| ELECON | 2022-05-23 | 104.62 | +157.8% | +13.5% |
| MAZDOCK | 2024-05-21 | 1436.90 | +152.2% | +8.3% |
| MAZDOCK | 2024-05-23 | 1488.90 | +151.9% | +7.6% |
| ENGINERSIN | 2023-05-04 | 97.70 | +151.2% | +35.4% |
| JSWHL | 2024-09-04 | 7666.00 | +145.0% | -3.5% |
| JASH | 2023-05-09 | 201.55 | +143.4% | +36.5% |
| VISACHROME | 2021-01-07 | 7.85 | +135.7% | +33.9% |
| VISACHROME | 2021-01-08 | 8.20 | +119.5% | +33.7% |

## 63_30_daily

1032 signals (12 Mar 2019 to 29 Dec 2026): 825 bought, 194 never crossed the trigger, 13 without Yahoo prices, 0 still pending.

| Term | Horizon | Trades | Up | Avg | Median | Avg best / worst | Nifty 500 avg | Beat Nifty 500 | Avg vs Nifty 500 |
|---|---|---|---|---|---|---|---|---|---|
| Short | 2 weeks | 819 | 56% | +3.3% | +1.2% | +7.5% / -4.2% | +0.6% | 53% | +2.7% |
| Short | 1 month | 803 | 58% | +4.9% | +2.6% | +12.3% / -6.0% | +1.2% | 54% | +3.6% |
| Medium | 3 months | 757 | 61% | +11.5% | +6.3% | +26.2% / -10.4% | +3.3% | 55% | +8.2% |
| Medium | 6 months | 735 | 63% | +16.9% | +8.6% | +38.9% / -13.8% | +5.8% | 56% | +11.1% |
| Long | 1 year | 694 | 63% | +30.0% | +15.0% | +63.3% / -18.8% | +11.2% | 54% | +18.8% |
| Long | 2 years | 630 | 69% | +67.0% | +29.2% | +116.6% / -22.7% | +26.6% | 51% | +40.4% |

### By market cap

| Marketcap | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| Unknown | 9 / – / – / – | 0 / – / – / – | 0 / – / – / – |
| Largecap | 244 / 59% / +2.3% / +1.4% | 216 / 63% / +13.7% / +9.5% | 202 / 68% / +29.8% / +20.0% |
| Midcap | 225 / 61% / +6.4% / +5.3% | 210 / 68% / +23.6% / +18.1% | 196 / 63% / +45.3% / +33.9% |
| Smallcap | 325 / 56% / +6.0% / +4.3% | 309 / 59% / +14.5% / +7.3% | 296 / 59% / +20.0% / +8.1% |

### By year bought

| Year | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| 2019 | 36 / 61% / +2.8% / +1.9% | 36 / 42% / -2.8% / +12.0% | 36 / 53% / +25.6% / +30.6% |
| 2020 | 30 / 50% / +0.9% / -2.1% | 30 / 63% / +7.3% / -5.1% | 30 / 77% / +41.9% / +8.3% |
| 2021 | 128 / 70% / +11.3% / +8.5% | 128 / 66% / +18.8% / +9.5% | 128 / 61% / +27.2% / +21.7% |
| 2022 | 97 / 51% / +2.1% / +3.7% | 97 / 57% / +13.7% / +13.2% | 97 / 59% / +32.5% / +26.2% |
| 2023 | 155 / 72% / +9.5% / +6.0% | 155 / 86% / +39.9% / +22.7% | 155 / 88% / +65.7% / +33.6% |
| 2024 | 190 / 53% / +3.2% / +2.7% | 190 / 55% / +8.9% / +6.3% | 190 / 47% / +4.5% / +1.3% |
| 2025 | 59 / 42% / +0.7% / -0.1% | 59 / 42% / +3.1% / +3.5% | 58 / 55% / +17.3% / +16.7% |
| 2026 | 108 / 49% / +0.2% / +0.3% | 40 / 60% / +12.1% / +11.1% | 0 / – / – / – |

### By sector (20+ buys)

| Sector | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| Auto | 83 / 59% / +4.1% / +2.6% | 77 / 70% / +16.7% / +8.7% | 71 / 72% / +38.3% / +25.0% |
| Bank | 36 / 56% / +1.9% / +0.7% | 23 / 83% / +21.9% / +16.1% | 21 / 76% / +29.9% / +17.2% |
| Building Materials | 35 / 69% / +7.8% / +6.3% | 35 / 46% / +0.2% / -4.2% | 35 / 49% / +5.8% / -4.4% |
| Chemicals | 71 / 63% / +6.8% / +4.8% | 69 / 59% / +12.3% / +5.3% | 67 / 60% / +21.4% / +11.9% |
| Consumer Discretionary | 32 / 53% / +8.2% / +6.8% | 31 / 52% / +15.1% / +11.8% | 29 / 52% / +53.7% / +35.7% |
| FMCG | 63 / 54% / +4.8% / +3.3% | 59 / 56% / +14.6% / +8.9% | 57 / 68% / +25.9% / +16.0% |
| Financials | 67 / 55% / +1.4% / +0.3% | 65 / 65% / +19.8% / +14.0% | 56 / 75% / +33.9% / +20.7% |
| Healthcare | 55 / 55% / +2.4% / +1.0% | 47 / 64% / +8.9% / +5.6% | 45 / 64% / +19.4% / +7.3% |
| I.T | 32 / 62% / +7.4% / +5.6% | 27 / 70% / +24.3% / +16.9% | 25 / 52% / +21.4% / +6.7% |
| Industrials | 64 / 61% / +5.3% / +4.4% | 64 / 64% / +20.9% / +15.3% | 61 / 64% / +38.2% / +25.7% |
| Metals & Mining | 43 / 63% / +9.2% / +7.7% | 41 / 63% / +20.8% / +13.5% | 38 / 68% / +25.9% / +16.3% |
| Realty | 50 / 42% / +0.2% / -0.1% | 42 / 57% / +16.0% / +10.8% | 41 / 51% / +29.2% / +21.0% |
| Services | 22 / 77% / +7.5% / +6.0% | 21 / 76% / +32.8% / +26.5% | 21 / 76% / +30.9% / +17.5% |
| Textiles | 22 / 64% / +4.0% / +3.4% | 22 / 55% / +7.9% / +2.5% | 22 / 36% / +1.2% / -5.7% |

**Best repeat stocks by average 1 year return** (at least 3 buys)

| Stock | Sector | Cap | Buys | Avg 1 month | Avg 6 months | Avg 1 year | Up after 1 year |
|---|---|---|---|---|---|---|---|
| GOKEX | Readymade Garments/Apparels | Midcap | 3 | +35.0% | +95.7% | +215.6% | 67% |
| GENUSPOWER | Consumer Discretionary | Midcap | 3 | +62.4% | +119.9% | +204.3% | 100% |
| TITAGARH | Industrials | Midcap | 3 | +14.2% | +66.6% | +169.3% | 100% |
| POWERMECH | Realty | Midcap | 3 | +7.4% | +40.7% | +143.3% | 67% |
| LUMAXTECH | Auto | Midcap | 4 | +34.8% | +85.0% | +135.1% | 100% |
| SHRIPISTON | Auto | Midcap | 3 | +8.3% | +31.4% | +132.3% | 100% |
| PKTEA | FMCG | Smallcap | 3 | -12.3% | +18.6% | +122.5% | 67% |
| ANDHRSUGAR | Chemicals | Smallcap | 3 | +9.1% | +61.4% | +111.7% | 100% |
| SAFARI | Plastic products | Midcap | 3 | +17.3% | +32.1% | +106.2% | 67% |
| BDL | Aerospace & Defence | Largecap | 5 | +8.5% | +93.1% | +98.2% | 100% |

**Worst repeat stocks by average 1 year return** (at least 3 buys)

| Stock | Sector | Cap | Buys | Avg 1 month | Avg 6 months | Avg 1 year | Up after 1 year |
|---|---|---|---|---|---|---|---|
| PAR | Healthcare | Smallcap | 3 | +4.9% | -5.4% | -59.5% | 0% |
| KOPRAN | Healthcare | Smallcap | 3 | +17.2% | -7.6% | -35.8% | 0% |
| GPIL | Metals & Mining | Midcap | 4 | +14.1% | +44.5% | -34.3% | 25% |
| RALLIS | Chemicals | Smallcap | 3 | +8.5% | -13.5% | -34.2% | 0% |
| VGUARD | Industrials | Midcap | 3 | -1.8% | -16.8% | -29.1% | 0% |
| PRAJIND | Industrials | Smallcap | 3 | +1.6% | -7.8% | -26.2% | 33% |
| ICICIBANK | Bank | Largecap | 4 | +3.1% | +7.3% | -18.5% | 0% |
| WELSPUNLIV | Textiles | Largecap | 3 | +4.8% | -13.5% | -17.7% | 0% |
| JKPAPER | Building Materials | Midcap | 3 | +21.9% | +7.5% | -16.3% | 0% |
| JAMNAAUTO | Auto | Smallcap | 3 | -3.7% | -8.3% | -12.3% | 0% |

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
| POWERMECH | 2022-08-10 | 522.50 | +280.9% | +12.1% |
| ZENTEC | 2023-02-15 | 215.90 | +274.7% | +35.3% |

## Bullish_Scanner

845 signals (05 Apr 2019 to 01 Jan 2027): 728 bought, 96 never crossed the trigger, 15 without Yahoo prices, 6 still pending.

| Term | Horizon | Trades | Up | Avg | Median | Avg best / worst | Nifty 500 avg | Beat Nifty 500 | Avg vs Nifty 500 |
|---|---|---|---|---|---|---|---|---|---|
| Short | 2 weeks | 718 | 55% | +2.3% | +1.2% | +6.8% / -4.4% | +0.9% | 50% | +1.4% |
| Short | 1 month | 702 | 60% | +5.8% | +3.6% | +12.6% / -6.2% | +2.2% | 52% | +3.6% |
| Medium | 3 months | 647 | 66% | +17.2% | +11.1% | +30.4% / -10.5% | +6.2% | 55% | +11.0% |
| Medium | 6 months | 617 | 69% | +29.2% | +19.0% | +50.1% / -13.5% | +12.0% | 58% | +17.2% |
| Long | 1 year | 603 | 67% | +50.5% | +28.8% | +86.9% / -17.4% | +20.9% | 54% | +29.7% |
| Long | 2 years | 534 | 69% | +69.8% | +41.7% | +132.1% / -21.8% | +33.3% | 53% | +36.5% |

### By market cap

| Marketcap | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| Unknown | 10 / 80% / +4.6% / +0.8% | 0 / – / – / – | 0 / – / – / – |
| Largecap | 298 / 61% / +5.2% / +2.7% | 266 / 70% / +30.3% / +17.6% | 260 / 71% / +52.0% / +30.2% |
| Midcap | 189 / 63% / +6.9% / +4.8% | 165 / 73% / +29.2% / +16.2% | 161 / 72% / +56.0% / +33.7% |
| Smallcap | 205 / 56% / +5.8% / +4.0% | 186 / 63% / +27.6% / +17.5% | 182 / 56% / +43.6% / +25.3% |

### By year bought

| Year | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| 2019 | 8 / – / – / – | 8 / – / – / – | 8 / – / – / – |
| 2020 | 144 / 71% / +7.8% / +2.3% | 144 / 88% / +44.7% / +18.0% | 144 / 90% / +90.9% / +42.5% |
| 2021 | 144 / 60% / +7.4% / +4.8% | 144 / 67% / +30.1% / +20.6% | 144 / 56% / +26.7% / +17.7% |
| 2022 | 43 / 40% / -2.2% / +0.0% | 43 / 42% / -0.5% / +2.8% | 43 / 56% / +25.5% / +17.3% |
| 2023 | 117 / 66% / +7.9% / +5.0% | 117 / 74% / +38.6% / +20.7% | 117 / 78% / +74.9% / +42.7% |
| 2024 | 82 / 52% / +4.1% / +4.0% | 82 / 55% / +12.9% / +7.7% | 82 / 48% / +8.9% / +4.6% |
| 2025 | 67 / 61% / +5.2% / +4.3% | 67 / 58% / +20.9% / +22.9% | 65 / 55% / +44.7% / +46.9% |
| 2026 | 97 / 56% / +4.0% / +3.1% | 12 / 67% / +26.8% / +25.4% | 0 / – / – / – |
| 2027 | 0 / – / – / – | 0 / – / – / – | 0 / – / – / – |

### By sector (20+ buys)

| Sector | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| Auto | 39 / 56% / +10.9% / +8.2% | 39 / 67% / +40.0% / +24.7% | 36 / 58% / +36.5% / +10.6% |
| Building Materials | 31 / 65% / +7.3% / +2.8% | 30 / 67% / +35.1% / +20.8% | 30 / 63% / +51.8% / +27.8% |
| Chemicals | 35 / 66% / +4.3% / +1.9% | 32 / 72% / +20.3% / +7.7% | 32 / 72% / +53.2% / +26.9% |
| Consumer Discretionary | 37 / 73% / +10.2% / +8.9% | 35 / 71% / +26.7% / +19.8% | 35 / 51% / +61.9% / +47.6% |
| Financials | 62 / 52% / +2.3% / +1.2% | 60 / 62% / +13.7% / +6.0% | 59 / 64% / +26.9% / +13.6% |
| Healthcare | 36 / 67% / +6.7% / +3.9% | 28 / 61% / +19.0% / +3.9% | 27 / 67% / +35.8% / +12.6% |
| I.T | 78 / 68% / +4.5% / +1.6% | 77 / 66% / +26.8% / +13.3% | 76 / 63% / +48.0% / +25.1% |
| Industrials | 75 / 60% / +8.6% / +7.3% | 61 / 79% / +43.3% / +32.2% | 58 / 76% / +83.6% / +62.9% |
| Metals & Mining | 53 / 70% / +8.3% / +5.5% | 53 / 72% / +37.4% / +25.8% | 52 / 63% / +45.2% / +24.7% |
| Realty | 49 / 53% / +2.1% / +0.1% | 49 / 69% / +24.5% / +13.2% | 49 / 67% / +48.9% / +30.4% |
| Textiles | 27 / 59% / +1.3% / -0.5% | 23 / 87% / +36.9% / +26.2% | 22 / 86% / +96.4% / +78.2% |

**Best repeat stocks by average 1 year return** (at least 3 buys)

| Stock | Sector | Cap | Buys | Avg 1 month | Avg 6 months | Avg 1 year | Up after 1 year |
|---|---|---|---|---|---|---|---|
| ATGL | Energy | Largecap | 3 | +30.9% | +120.3% | +394.9% | 100% |
| SBC | Textiles | Smallcap | 9 | +8.0% | +42.9% | +185.5% | 78% |
| APLAPOLLO | Industrials | Largecap | 4 | +25.1% | +97.6% | +185.2% | 100% |
| TATAELXSI | I.T | Largecap | 3 | +9.7% | +59.2% | +175.0% | 100% |
| MAHASTEEL | Metals & Mining | Smallcap | 5 | +34.1% | +117.1% | +159.2% | 100% |
| GVT&D | Industrials | Largecap | 3 | +9.0% | +96.6% | +147.1% | 100% |
| ANANTRAJ | Realty | Midcap | 9 | +2.5% | +53.2% | +139.3% | 89% |
| APARINDS | Industrials | Largecap | 8 | +6.6% | +45.3% | +122.0% | 100% |
| PGIL | Readymade Garments/Apparels | Midcap | 3 | +3.1% | +6.5% | +120.7% | 33% |
| TFCILTD | Financials | Midcap | 4 | -7.5% | +5.7% | +117.4% | 25% |

**Worst repeat stocks by average 1 year return** (at least 3 buys)

| Stock | Sector | Cap | Buys | Avg 1 month | Avg 6 months | Avg 1 year | Up after 1 year |
|---|---|---|---|---|---|---|---|
| GLAND | Healthcare | Largecap | 3 | -3.2% | -9.8% | -24.8% | 0% |
| TATASTEEL | Metals & Mining | Largecap | 4 | +10.2% | -11.5% | -22.5% | 0% |
| SIRCA | Building Materials | Smallcap | 3 | -4.0% | -19.9% | -22.2% | 0% |
| BSOFT | I.T | Midcap | 5 | +2.8% | -9.0% | -17.8% | 20% |
| AIIL | Financials | Largecap | 5 | -3.0% | -23.5% | -15.4% | 0% |
| HEROMOTOCO | Auto | Largecap | 3 | -10.6% | -14.0% | -11.5% | 0% |
| AUROPHARMA | Healthcare | Largecap | 3 | +0.4% | +6.9% | -10.4% | 33% |
| HINDALCO | Metals & Mining | Largecap | 3 | +5.3% | +19.6% | -10.3% | 0% |
| ANGELONE | Financials | Largecap | 4 | -0.8% | -7.4% | -6.9% | 25% |
| COFORGE | I.T | Largecap | 5 | -3.1% | -2.1% | -4.3% | 20% |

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

863 signals (16 May 2019 to 15 Dec 2026): 763 bought, 95 never crossed the trigger, 5 without Yahoo prices, 0 still pending.

| Term | Horizon | Trades | Up | Avg | Median | Avg best / worst | Nifty 500 avg | Beat Nifty 500 | Avg vs Nifty 500 |
|---|---|---|---|---|---|---|---|---|---|
| Short | 2 weeks | 763 | 56% | +3.4% | +2.5% | +9.0% / -5.1% | +0.7% | 54% | +2.7% |
| Short | 1 month | 758 | 57% | +6.4% | +3.3% | +15.2% / -7.3% | +1.8% | 53% | +4.6% |
| Medium | 3 months | 738 | 64% | +19.3% | +9.8% | +35.7% / -11.8% | +5.7% | 54% | +13.6% |
| Medium | 6 months | 682 | 69% | +37.0% | +23.6% | +63.4% / -15.0% | +10.7% | 64% | +26.2% |
| Long | 1 year | 676 | 66% | +60.3% | +31.4% | +110.1% / -19.2% | +16.2% | 58% | +44.1% |
| Long | 2 years | 649 | 66% | +70.4% | +32.9% | +153.3% / -24.4% | +25.2% | 54% | +45.2% |

### By market cap

| Marketcap | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| Unknown | 0 / – / – / – | 0 / – / – / – | 0 / – / – / – |
| Largecap | 163 / 58% / +7.4% / +4.8% | 151 / 73% / +37.9% / +25.9% | 151 / 73% / +80.9% / +62.0% |
| Midcap | 218 / 56% / +4.8% / +2.7% | 191 / 73% / +39.7% / +28.2% | 188 / 70% / +62.6% / +44.7% |
| Smallcap | 377 / 58% / +6.9% / +5.6% | 340 / 65% / +35.0% / +25.3% | 337 / 61% / +49.8% / +35.7% |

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
| 2026 | 81 / 41% / +1.9% / +2.8% | 5 / – / – / – | 0 / – / – / – |

### By sector (20+ buys)

| Sector | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| Auto | 34 / 59% / +8.7% / +6.4% | 31 / 71% / +48.8% / +35.2% | 31 / 71% / +51.6% / +33.0% |
| Chemicals | 32 / 62% / +8.1% / +6.4% | 28 / 82% / +30.8% / +19.5% | 28 / 89% / +51.9% / +34.8% |
| Consumer Discretionary | 54 / 50% / +2.9% / +2.1% | 49 / 65% / +25.7% / +16.2% | 48 / 56% / +41.7% / +28.1% |
| Energy | 23 / 39% / +1.4% / -0.9% | 20 / 85% / +44.3% / +32.0% | 20 / 75% / +79.3% / +60.9% |
| FMCG | 25 / 48% / +0.2% / -0.7% | 24 / 58% / +21.5% / +11.3% | 24 / 67% / +55.7% / +34.1% |
| Financials | 53 / 60% / +10.3% / +7.6% | 49 / 69% / +28.5% / +18.7% | 49 / 59% / +34.7% / +21.7% |
| Healthcare | 35 / 37% / +0.2% / -0.8% | 31 / 48% / +8.4% / -2.9% | 28 / 43% / +20.6% / -0.9% |
| I.T | 73 / 66% / +6.3% / +3.6% | 68 / 74% / +53.4% / +39.1% | 68 / 75% / +78.8% / +54.7% |
| Industrials | 119 / 60% / +8.8% / +7.0% | 100 / 73% / +46.5% / +36.5% | 100 / 75% / +95.7% / +78.3% |
| Metals & Mining | 70 / 56% / +6.3% / +4.1% | 68 / 66% / +27.2% / +16.0% | 66 / 58% / +49.4% / +35.7% |
| Realty | 66 / 62% / +6.4% / +4.9% | 65 / 55% / +21.1% / +12.6% | 65 / 57% / +34.2% / +23.0% |
| Textiles | 39 / 64% / +8.0% / +7.3% | 36 / 83% / +78.4% / +68.2% | 36 / 72% / +76.4% / +67.9% |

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

## U_Reclaim

13 signals (17 Dec 2026 to 01 Jan 2027): 5 bought, 7 never crossed the trigger, 0 without Yahoo prices, 1 still pending.

| Term | Horizon | Trades | Up | Avg | Median | Avg best / worst | Nifty 500 avg | Beat Nifty 500 | Avg vs Nifty 500 |
|---|---|---|---|---|---|---|---|---|---|

### By market cap

| Marketcap | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| Unknown | 0 / – / – / – | 0 / – / – / – | 0 / – / – / – |
| Largecap | 0 / – / – / – | 0 / – / – / – | 0 / – / – / – |
| Midcap | 0 / – / – / – | 0 / – / – / – | 0 / – / – / – |
| Smallcap | 0 / – / – / – | 0 / – / – / – | 0 / – / – / – |

### By year bought

| Year | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|
| 2026 | 0 / – / – / – | 0 / – / – / – | 0 / – / – / – |
| 2027 | 0 / – / – / – | 0 / – / – / – | 0 / – / – / – |

### By sector (20+ buys)

| Sector | 1 month: n / up / avg / vs index | 6 months: n / up / avg / vs index | 1 year: n / up / avg / vs index |
|---|---|---|---|

## If I had bought on the alerts

Every buy alert from 2026-12-21 (when all three scanners have backtest data) to 2026-12-31, starting with ₹10L: each buy is 1/15 of the portfolio's value at the time (profits reinvested), at most 15 open, first come first served, one position per stock, after costs.

| Scanner | Trades | Win rate | Avg | Avg win / loss | Avg days |
|---|---|---|---|---|---|
| 63_30_daily | 2 | 0% | -9.68% | – / -9.7% | 2 |
| Bullish_Scanner | 1 | 0% | -9.92% | – / -9.9% | 9 |
| U_Reclaim | 3 | 0% | -9.97% | – / -10.0% | 5 |
| All | 6 | 0% | -9.86% | – / -9.9% | 5 |

| | Alerts portfolio | Nifty 500 |
|---|---|---|
| ₹10L became | ₹9.6L | ₹9.9L |
| Yearly growth (CAGR) | -76.9% | -34.3% |
| Worst fall from a peak | -3.9% | -2.0% |
| Trades taken / skipped (no free slot) | 6 / 0 | |
| Win rate of trades taken | 0% | |

| Year | Alerts portfolio | Nifty 500 |
|---|---|---|
| 2026 | -3.9% | -1.1% |

Open positions are counted at cost until sold. The current year is year-to-date.

## Breakout rule (the live alert rule)

Buy when the price trades above the signal day's high within 2 sessions. After a close below the 20-day EMA, sell on a stop at that day's low (cancelled if it closes back above), a 10% stop, at the next open if not +3% after 15 sessions, or after 250 sessions. Wkly_upswing only when daily ATR(14) is under 4% of the close. Filter: . 0.25% costs.

| Group | Trades | Win rate | Avg | Avg win / loss | Average / stop / time | Avg days | ₹ on ₹1L a trade |
|---|---|---|---|---|---|---|---|
| 6330 | 10 | 20% | -5.77% | +1.3% / -7.5% | 90% / 10% / 0% | 9 | -57,690 |
| 6330_BO | 233 | 43% | +3.70% | +16.7% / -6.1% | 67% / 15% / 0% | 23 | 862,120 |
| 63_30_daily | 764 | 45% | +4.94% | +19.0% / -6.6% | 69% / 15% / 0% | 24 | 3,772,900 |
| Bullish_Scanner | 688 | 44% | +6.85% | +24.7% / -6.9% | 77% / 12% / 0% | 24 | 4,710,200 |
| Dip_Watch | 743 | 43% | +7.16% | +26.6% / -7.3% | 74% / 18% / 0% | 21 | 5,320,160 |
| U_Reclaim | 3 | 0% | -9.97% | +nan% / -10.0% | 33% / 67% / 0% | 5 | -29,900 |
| Largecap | 766 | 42% | +3.79% | +17.1% / -5.9% | 77% / 8% / 0% | 22 | 2,901,880 |
| Midcap | 661 | 48% | +6.75% | +21.7% / -7.0% | 71% / 15% / 0% | 25 | 4,460,840 |
| Smallcap | 987 | 42% | +7.40% | +27.9% / -7.6% | 70% / 21% / 0% | 22 | 7,307,980 |
| **All** | 2441 | 44% | +5.97% | +22.6% / -6.9% | 72% / 15% / 0% | 23 | 14,577,790 |

## Reading this

- Average vs median: a high average with a low median means a few big winners carry the result; most buys did worse than the average.
- Compare with the Nifty 500 column: a scanner adds value only when its picks beat the index.
- Stocks Yahoo no longer lists (delisted, renamed) are missing, which flatters long-term results a little (survivorship bias).
- No costs, taxes or stop-loss are included; real results will be lower, and holding with no stop means sitting through every drawdown shown in 'Avg best / worst'.
