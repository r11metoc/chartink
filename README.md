# Chartink scanner tracker

A bot that runs entirely on GitHub. It reads the three scanners on the
Chartink dashboard [Atlas NG Scanners](https://chartink.com/dashboard/45863)
(`63_30_daily`, `Bullish_Scanner`, `Wkly_upswing`), applies one fixed
breakout rule to every signal, keeps a paper portfolio, and shows it all on a
phone app and in Telegram.

- App: <https://r11metoc.github.io/chartink/> (install: Chrome ⋮ → Add to Home
  screen, or Safari Share → Add to Home Screen)
- Paper trades and information only. Not advice.

## The rule

- **Buy** at the next open after the signal candle closes (Monday's open after a
  `Wkly_upswing` week). Since 15 Nov 2026; before that a buy-stop at the signal
  candle's high for 3 sessions (5 weekly). Rule lab (`scripts/rule_lab.py`,
  `reports/rule_lab_backtest.md`; 4 buy x 8 sell rules, ₹10L, 15 shared slots,
  2019-26): next open + 30-day EMA exit 31.0% a year, worst fall −9.5%, vs
  24.5% / −9.4% for the buy-stop; better in 2019-22 (36.2% vs 28.7%) and
  2023-26 (26.0% vs 20.5%). +5% target with a 15% stop won 80% of trades
  (32.6% a year) but fell −15.1% and was weaker in 2019-22.
- **Sell**: at the next open after a close below the 30-day EMA; **time-out**:
  at the next open if the close 15 sessions after the buy is not at least +3%
  (since 27 Nov 2026); 15% stop-loss for every scanner; at most 250 sessions.
  Rule lab 2019-26 with the 27 Nov exports (Bullish_Scanner + 63_30_daily with
  the 4-7% day-gain rule + Wkly_upswing, ₹10L, 15 slots): 27.3% a year, worst
  fall −10.5%, 46% won, vs 25.6% / −10.8% / 41% without the time-out; better in
  both 2019-22 (27.4% vs 25.3%) and 2023-26 (27.3% vs 26.0%).
- **Slots**: 15 positions, one per stock. When short of slots on a day: the
  **ML ranker**'s order while it passes its walk-forward test (below), else mid
  caps first, then large, then small.
- **Filters**: `Wkly_upswing` only when ATR(14) < 4% of price. (The
  `63_30_daily` 10%-of-the-52-week-high filter was dropped on 27 Nov 2026.)
- **Backtest files** (`data/backtest/`, 27 Nov 2026): the user's Chartink exports
  with the weekly/monthly look-ahead removed (`honest_filter2.py`,
  `honest_monthly_high.py 0.85`).
- **30 Nov 2026: Wkly_upswing removed.** The scan was changed on Chartink into a
  daily scan (3,250 signals 2019-26, 11.3% a year alone, -25.6% worst fall) and
  its widget was taken off the dashboard. The bot now trades Bullish_Scanner +
  63_30_daily only (`nifty_lab.py`, 2019-26, 15 slots: 25.2% a year, worst fall
  -11.1%). The old weekly export is kept in `data/backtest_archive/`.
- Changed on 13 Nov 2026 from a 50-day simple average exit and a 12% stop (15%
  weekly): better in both 2019-22 and 2023-26 with a smaller worst fall
  (2019-26, ₹10L, 15 slots: 26.9% a year and −9.2% worst fall vs 24.3% and
  −14.1%). Tested and worse: 10/20-session buy-stops (25.9%), no weekly
  volatility filter (25.2%); for the weekly scanner, buying at the next open
  instead of the buy-stop (25.8%).
- Returns are after 0.25% round-trip costs.

Backtest Feb 2019 to Nov 2026 (`reports/stock_outcomes.md`, the app's Backtest
page; refreshed every Saturday): 6,487 trades, +4.2% a trade, 43% wins, held
about 31 days; ₹10L in 15 slots became about ₹62L, 26.6% a year, worst fall
−9.2%, against the Nifty 500's 13.2% a year and −38%. Tested and rejected: Nifty trend filter, skipping small caps, volume or
sector ranking, buying pullbacks, +8% targets, trailing stops, a 20-day exit,
longer buy-stop windows.

## ML slot ranker (`scripts/ranker.py`, `reports/ml_ranker.md`)

The rule gives far more signals than 15 slots hold (the backtest took about 1
in 8), so on a full day the order decides the result. A logistic regression on
25 facts known at the signal close (recent returns, distance from the
20/50/200-day averages and the 52-week high, RSI, ATR, volume, turnover, the
signal candle, the Nifty's trend, scanner, market cap) estimates which signals
are likelier to work. It never adds or skips a trade; it only orders them.

- **Walk-forward test**: each year from 2020 is scored by a model trained only
  on trades closed before that year.
- **Gate**: switched on only if, on those unseen years, the ML-ordered
  portfolio beats the fixed order in both halves, its worst fall is no more
  than 1 point worse, and its top half beat its bottom half in two thirds of
  the years. Re-checked every Saturday; it switches itself off if it fails.
- **First test (13 Nov 2026)**: passed. 2020-26: 35.8% a year vs 30.3%, worst
  fall −7.1% vs −9.2%; 2020-22 41.8% vs 40.7%, 2023-26 31.4% vs 22.8%. Weak
  per trade (AUC 0.51), but the top fifth of scores averaged +6.3% a trade vs
  about +3.8% for the rest. With 60 random orders the same trades made 21-30%
  a year, so part of the gap can be luck. Gradient-boosted trees did worse.
- Live: every signal gets an **ML rank** (0-100) shown on buy-stops, in
  Telegram and in the Journal; the app's **ML** page shows the test.

## The app

**Today**: the holding count and P&L, **To do** (sells and buys at the next open; tap a buy-stop for its fundamentals) and **On the scanners
now** (every stock in the latest scan and what the rule did with it).

**More** (swipe left/right between pages on a phone):
- **Breakouts**: every signal of the last 90 days, its price vs its own trigger,
  and what the paper book did with it (holding, sold, no free slot, skipped…).
- **Holdings**: done this week, open positions, sold trades.
- **Journal**: every paper trade with why it was bought and sold, the ML rank,
  and a small chart of the price, the 30-day EMA and the trigger.
- **Market**: Nifty 50 / Nifty 500 vs their 50- and 200-day averages, India
  VIX, breadth, sectors gaining or losing picks (context only), results coming
  for holdings and buy-stops, and the **Data check** (scan freshness, prices,
  every paper trade against the daily prices, fundamentals coverage).
- **Ranking**: scanner stocks ordered by the investment matrix (below).
- Sectors, Backtest, **ML** (the slot ranker's status and test), Fundamentals,
  Upload, How it works.

## Fundamentals (information only)

- **Your main screen** (`scripts/main_screen.py`): price > 80% of the 52-week
  high, market cap ₹100–5,000 Cr, ROCE > 15, OPM > 5, debt/equity < 1.1,
  pledge = 0, promoter > 55, profit growth > 40 or quarterly YoY > 100, debtor
  days < 150, P/E < 20. Plus your Valuepick score (`scripts/valuepick_score.py`).
  Banks: ROE in place of ROCE; OPM, debt/equity and debtor days don't apply.
- **Scanner stocks**: figures from each stock's Screener.in company page
  (`scripts/screener_company.py`, monthly, a few seconds apart), Yahoo as the
  fallback. Screener allows personal viewing only, so the figures live in a
  git-ignored cache carried in GitHub's private Actions cache; the public app
  shows pass/fail and which conditions fail, Telegram shows the figures.
  Pledge isn't on Screener's public pages.
- **More → Fundamentals** (`scripts/fundamental_scan.py`): every stock in
  your latest uploaded Screener export, ranked by Valuepick (Shortlist,
  Check flags, Maybe, Your screen). A new upload replaces the old list.
- **Results dates** (`scripts/market.py`): board-meeting dates from each
  stock's Screener announcements, read daily for held, buy-stop and scanner
  stocks (BSE's calendar is blocked from GitHub; Yahoo is used for large caps).

## Investment matrix (`scripts/matrix.py`, information only)

Tap a stock for its matrix; **More → Ranking** orders every scanner stock.

- **Eight checks** (weight): profit growing (20), sales growing (15), cash backs
  profit (15), price vs its own median P/E (15), debt (10), inventory days (10),
  operating margin (10), promoter holding (5). Pass = full weight, part = half.
  Quarters are compared with the same quarter a year earlier. Checks without
  data are left out of the score; under 70% covered = "Not enough data". For
  lenders, cash, debt, inventory and margin don't apply.
- **Verdict**: *Avoid* (profit down on the year two quarters running), else
  *Stretched* (P/E ≥ 2× its median of the last five year-ends), else *Study
  further* (score ≥ 75, sales and profit both up two quarters), else *Wait*.
- **Rank**: verdict, then score, then RS rating.
- **Data**: the stock's Screener page (consolidated; standalone when that is
  out of date or has no cash flows; re-read monthly, and two days after
  results for watched stocks) and Yahoo year-end prices for the median P/E. Figures stay in
  the private cache; the app shows only pass/fail, stage, score and rank.
- **Not backtested**: the limits come from studying one company (Sheetal Cool,
  2022-26), and there are no point-in-time fundamentals to test them on.

## Telegram

The bot pushes only **Today's actions** (set a buy-stop, bought, sell, closed).
Everything else on request, answered within about 15 minutes
(`scripts/telegram_commands.py`, only from your chat):
`/today`, `/holdings`, `/scanners`, `/breakouts`, `/fundamentals`, `/help`.

## Uploads (More → Upload)

Uses your own fine-grained GitHub token (only this repo; Contents and Actions:
read and write), saved in your browser only.
- **Chartink backtest export** → replaces `data/backtest/<scanner>.csv`, then
  starts the retrain and a scan.
- **Screener export** (Excel or CSV) → `data/fundamentals/uploads/`, replacing
  the previous one, then starts a scan.

## Schedule and workflows

- **Timer** (`keeper.yml`): GitHub runs short-interval schedules only every few
  hours, so this job stays up ~5.5 hours, starts `scan.yml` in auto mode every
  15 minutes, then restarts itself (its own 3-hourly schedule only revives it).
- **Scan** (`scan.yml`): the gate (`scripts/slot_gate.py`) scans once per slot,
  10:00, 13:00 and 15:00 IST, Mon–Fri (each slot open until the next, the last
  until 20:00). A scan reads the dashboard (`scrape_dashboard.py`, waits until
  every widget's rows stop changing), repairs half-read scans
  (`db.repair_partial_reads`), refreshes prices (Yahoo), the results calendar
  and fundamentals, sends Telegram alerts, rebuilds `site/data.json`, commits
  `data/chartink.db` and publishes the app. Manual runs: Actions → "Chartink
  breakout scan" → Run workflow.
- **Weekly retrain** (`signal_model.yml`): Saturday 08:47 IST, or Run
  workflow (the app starts it after a backtest upload). Fetches prices for
  every scanner hit, re-runs the live rule (`scripts/stock_outcomes.py`),
  retrains the ML ranker with its walk-forward test and commits
  `data/model/performance.json`, `data/model/ranker.json` and the reports.

## Setup (one time)

1. Telegram: create a bot with @BotFather, add repo secrets
   `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`.
2. Settings → Pages → Source: **GitHub Actions**.
3. Actions → "Timer" → Run workflow (once; it keeps itself running).

## Updating from a PC

Updates arrive as a git bundle. In the repo folder, paste one block like this
(it stops at the first error and deletes the bundle only after a successful
push):

```
git fetch origin claude/scanner-github-breakout-tracking-p7spin
if ($LASTEXITCODE -eq 0) { git reset --hard FETCH_HEAD }
if ($LASTEXITCODE -eq 0) { git fetch <bundle> HEAD }
if ($LASTEXITCODE -eq 0) { git cherry-pick <base>..FETCH_HEAD }
if ($LASTEXITCODE -eq 0) { git push }
if ($LASTEXITCODE -eq 0) { Remove-Item <bundle>; "UPDATE DONE" }
```

## Data

`data/chartink.db` (SQLite): `runs`, `results` (every stock in every scan),
`breakouts` (stocks new to a scanner vs its previous scan), `daily_prices`,
`backtest_hits`, `slots`, `fundamentals` (Yahoo), `results_calendar`,
`yahoo_events`, `dip_alerts`.

```bash
sqlite3 data/chartink.db "select * from breakouts order by detected_at desc limit 20;"
```

Backtest exports: `data/backtest/<scanner>.csv` (Chartink's Date, Symbol,
Marketcapname, Sector). Scanner names come from each widget's title on the
dashboard (`scrape_dashboard.py`); `CHARTINK_SCANNER_NAMES` overrides them.
