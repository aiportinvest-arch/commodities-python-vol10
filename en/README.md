# Code for *Commodities: Measure Only What the Evidence Shows* (Python, 10)

Author: Jason Lee. The experiment scripts and their saved output, one folder per chapter.

| Folder | Chapter | Scripts |
|---|---|---|
| `ch01/` | Chapter 1  What This Book Promises: Measurement and Pre-Registration | ch01_real.py, ch01_try.py |
| `ch02/` | Chapter 2  Reading the Basic Risk Numbers: Index, Volatility, Drawdown, Tail | ch02_real.py, ch02_try.py |
| `ch03/` | Chapter 3  What the Data Are and What They Cannot Show: Not Mixing Frequencies or Markets | ch03_real.py, ch03_try.py |
| `ch04/` | Chapter 4  The Site's Risk Tools: Overview, Risk Table, Drawdowns, Correlation | ch04_headline.py, ch04_rank_windows.py, ch04_site_metals.py |
| `ch05/` | Chapter 5  Regimes, Volatility Cone, Time Machine, Strategy Lab: Four Screens That Turn One Number into a Range | ch05_regime_synth.py, ch05_site_regime.py, ch05_volcone_node.py |
| `ch06/` | Chapter 6  Reading Fund Structure: 40 Korea-Listed Commodity and Currency ETFs | ch06_daily_reset.py, ch06_keys.py, ch06_site_etf.py |
| `ch07/` | Chapter 7  Metals: Gold, Silver, Platinum, Industrial Metals | ch07_month_avg.py, ch07_screen_vol.py, ch07_wb_episodes.py |
| `ch08/` | Chapter 8  Energy: Crude, Natural Gas, Fuels, Carbon | ch08_big_days.py, ch08_eia_calendar.py, ch08_hh_share.py |
| `ch09/` | Chapter 9  Grains: Slow and Smooth, Yet Risky | ch09_menu_rule.py, ch09_nass_check.py, ch09_survey_avg.py |
| `ch10/` | Chapter 10  The Dollar and Currencies: A Price or a Ratio? | ch10_h10_check.py, ch10_invert.py, ch10_universe_diff.py |
| `ch11/` | Chapter 11  Moving Together: Diversification, Crises, Regimes | ch11_corr_blocks.py, ch11_crash_check.py, ch11_regime_runs.py |
| `ch12/` | Chapter 12  The Dollar and Commodities Together: A Korean Investor's Currency Exposure | ch12_dollar_months.py, ch12_hedge_breakeven.py, ch12_hedge_kr.py |
| `ch13/` | Chapter 13  The Slot: How Commodities Enter a Portfolio | ch13_risk_contrib.py, ch13_slot_caps.py, ch13_slots_together.py |
| `ch14/` | Chapter 14  Sizing the Slot: Loss Limit, Volatility Target, Cost | ch14_cost_turnover.py, ch14_slot_cap.py, ch14_voltarget_check.py |
| `ch15/` | Chapter 15  Rebalancing, Spreading In, and the Baseline: Compare With Doing Nothing | ch15_dca_windows.py, ch15_rebalance.py, ch15_risk_share.py |
| `ch16/` | Chapter 16  Four Investor Profiles: Hypotheses, Not Prescriptions | ch16_h3_synth.py, ch16_regime_corr.py, ch16_underwater.py |
| `ch17/` | Chapter 17  Practice: Accounts and Fees, a Tax Placeholder, a Check Calendar, Six Steps | ch17_fee_calendar.py, ch17_josa_check.py, ch17_routine_screens.py |
| `ch18/` | Chapter 18  Pre-Registered Research: Publishing the Design | ch18_holm_check.py, ch18_registry_check.py, ch18_target_recalc.py |
| `ch19/` | Chapter 19  What This Book Cannot Tell You, and How to Keep It Current | ch19_asof_age.py, ch19_i18n_check.py, ch19_manifest_diff.py |

Run: `python -B chNN/<script>.py` (Python 3.10+). Saved output is in `chNN/out/`. The sites' own source code is not included; scripts that need it say so.

MIT License · © 2026 Jason Lee
