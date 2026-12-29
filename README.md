# Gaps in Binance's public futures files

Binance gives away the history of its USD-M futures, file by file, at [data.binance.vision](https://data.binance.vision). There is no better free source. Some days are missing in it, and nothing tells you: there is no empty cell and no error, only rows that are not there.

This repository has two things:

- **`holes.csv`**: every gap found in the files of 688 USDT contracts on coins, November 2020 to November 2026 (16 million hourly bars): file, contract, first and last missing hour, and where the hours can still be found.
- **`fill_gaps.py`**: a short program that loads bars without gaps. It takes the monthly files, then the daily files, then the API, and says where each bar came from. Python only, nothing to install.

```
python fill_gaps.py SOLUSDT 2022-02-01 2022-04-30 > sol.csv
2136 bars: {'daily': 120, 'monthly': 2016}
```

**Why it matters:** ask how far SOL moved in the 24 hours before 3 April 2022, 00:00 UTC. A program that counts 24 rows back in the monthly file lands on 31 March and says +10.9%. The truth is -2.0%.

## Bars (klines)

Missing in the monthly files, whole in the daily files, in every interval from one minute to one day:

| Days (UTC) | Contracts |
|---|---|
| 26 to 28 February 2022 | 48 |
| 1 and 2 April 2022 | 49 |
| 17 April, 9 June, 10 to 12 August 2022 | BNXUSDT |
| 1 to 11 February 2023 | BNXUSDT |

The 49: FIL, FLM, FLOW, FTM, GMT (April only), GRT, GTC, HBAR, HOT, IMX, IOTA, KNC, KSM, LINA, LIT, LRC, LTC, LUNA, MANA, MASK, MKR, NEAR, OCEAN, OGN, OMG, ONE, PEOPLE, RLC, ROSE, RSR, RVN, SAND, SKL, SOL, STORJ, SUSHI, TRB, TRX, UNFI, VET, WAVES, XEM, XLM, XRP, YFI, YFII, ZEC, ZEN, ZIL.

**28 October 2024, 20:00 to 21:13 UTC, is another kind of gap.** All 302 contracts that were open have bars without a single trade, in the monthly and in the daily files. The `aggTrades` files have the trades, the one-minute bars of the API nearly all of them. The hourly bars of the API for 20:00 and 21:00 are cut short too.

## Premium, mark and index price

Days missing in the monthly `premiumIndexKlines` files, whole in the daily files:

| Days (UTC) | Contracts |
|---|---|
| 1 July 2021 | 98 of 98 |
| 24 to 27 July 2021 | 99 of 99 |
| 2 October 2022 | 80 of 132 |
| 24 February 2023 | 44 of 138 |
| 9 April 2023 | 88 of 154 |
| 29 June 2026 | 226 of 226 |

29 June 2026 is missing in the monthly mark price and index price files as well. Twenty contracts that were new in spring 2026 have no premium file at all for up to 57 days between 29 April and 28 June, neither monthly nor daily; the API has them.

## Open interest and long/short ratios (metrics)

- The files begin on 1 December 2021, those of BTCUSDT on 1 September 2020.
- Both ratios of the top traders are empty from 20 January to 14 December 2022, apart from 27 May to 24 June and three single days. The takers' ratio is empty from 20 January to 9 May 2022, apart from the same three days.
- 16 February 2024 ends at 13:30 UTC for every contract. The API keeps open interest for 30 days only, so that is gone.
- Now and then one line gives an open interest of zero for a hundred contracts and more, for example on 11 April 2025 at 13:00 and on 21 July 2025 at 17:00. Read zero as missing.
- **Sort the rows by `create_time` first.** Nearly all daily files since 2024 are no longer in the order of time: Binance wrote the days up to 15 November 2026 anew between mid-November and 22 December 2026.
- **`create_time` is the end of the 5-minute window** in every file as it lies there now. Files of 25 June to 15 November 2026 that were saved before the rewrite carry the start instead: add five minutes, or load them again. Checked on 72 files of six contracts against the taker volume of the 5-minute bars ([how](https://github.com/binance/binance-public-data/issues/558#issuecomment-8198170186)).

## Files that go on after the end

When Binance closes a contract, its bar files go on: the last price, no trades, month after month. 154 contracts are like that. Cut every contract after its last bar with a trade.

Twelve symbols came back after such a stretch: AERGO, AIA, BNX, CTK, CVC, CVX, ICP, LIT, MAVIA, PUMP, SLP, TLM. Behind LITUSDT and PUMPUSDT there is another coin now, BNX was split 1 to 100, and ANTUSDT, MDTUSDT and NUUSDT are contracts on stocks today. Begin each of them anew.

## What is whole

The funding files: 2.77 million payments, not one missing. The trade files were not gone through.

---

Counted on 28 December 2026, the metrics files looked at again on 29 December. Binance may repair a file at any time; if you know a gap that is not in the list, or one that has been closed, please open an issue. The longer story is [here](https://goat-lighthouse.site/journal/binance-futures-data-missing-days). Not connected with Binance.

Takashi Doyle. The program is under the MIT license, the list is free for any use.
