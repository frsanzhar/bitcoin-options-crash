# How far did the Bitcoin volatility shock travel?

*An intraday event study of Deribit options, 10–11 October 2025*

**[Live demo · Replay the Bitcoin options sell-off](https://frsanzhar.github.io/bitcoin-options-crash/)**

The replay opens at the index low. Choose **Start** and **Play** to follow all 72 intervals, or use the slider to compare expiries at a particular time.

When Bitcoin fell on 10 October, the holder of an option expiring the next morning had only a few hours left for the price to recover. A December contract covered another eleven weeks of uncertainty. If traders revised their assessment of just the next few hours, how differently would the two contracts reprice?

[Block Scholes’ account of the sell-off](https://insights.deribit.com/industry/crypto-derivatives-analytics-report-week-42-2025/) describes a shift towards puts. This study asks two more specific questions. How much did implied volatility rise at each expiry **during the same interval**? Within each expiry, did out-of-the-money puts reprice more than calls at comparable distances from the index?

The distinction matters because the largest move and the earliest move need not coincide. A change in the relative price of downside protection can also be obscured by a rise in volatility across the entire market. A single episode can establish how these measures moved together. It cannot establish that trading in one contract caused another to reprice.

## Abstract

We replay 44,602 Bitcoin option trades over eighteen hours. The lowest index observation in the sample occurred at 21:19 UTC, 13.78% below the first observation. In the surrounding quarter-hour, median near-the-money implied volatility (IV) rose **66.13 percentage points** above its midday level for the next day's expiry and **8.10 points** for December. The response weakened with maturity across all four expiries. Yet the December revision was larger when expressed as variance accumulated over the remaining life of the contract. This reversal helps explain why a sharp rise in short-dated annualised IV is compatible with a substantial revision to longer-horizon risk. The evidence for a uniform increase in the relative price of puts is weaker and depends on the interval examined.

## 1. What does the replay measure?

We use the [Deribit trade history endpoint](https://docs.deribit.com/api-reference/market-data/public-get_last_trades_by_currency_and_time) from 12:00 UTC on 10 October to 06:00 UTC on 11 October 2025. Each execution records a contemporaneous Bitcoin index level and, where available, the implied volatility corresponding to its transaction price. IV expresses the volatility input consistent with a price under the exchange's pricing convention. It incorporates the price investors are willing to pay to transfer risk. It need not equal the volatility subsequently realised.

The first index observation was USD 121,608.12. The lowest was USD 104,855.74 at 21:19:52 UTC. These are observations at option trade times. The index may have reached other levels between trades. To compare expiries under the same market conditions, we select the interval containing this low **once for the entire panel**. Choosing each contract's most dramatic interval separately would confuse differences in timing with differences in magnitude.

We divide the tape into 72 consecutive quarter-hours, labelled by their **closing time**. The observation labelled 21:30 includes trades from 21:15 up to, but excluding, 21:30. The opening two hours form a common reference period. For expiry $e$ and strike group $g$, the change in interval $t$ is

$$
\Delta \sigma_{e,g,t} =
\operatorname{median}_{i \in (e,g,t)}(IV_i)
- \operatorname{median}_{i \in (e,g,\mathrm{reference})}(IV_i).
$$

The baseline pools individual trades. More active minutes therefore carry more weight. We require ten reference trades and five trades in a subsequent interval. A missing comparison remains blank. The replay withholds changes until the reference period has closed.

### Which options are comparable?

We follow four fixed expiries to avoid switching contracts as the market falls. At each trade, we compare strike $K$ with the contemporaneous index $S$ using $m=(K-S)/S$.

| Group | Eligible contracts |
| --- | --- |
| Near the money | Puts and calls within 3% of the index, including both boundaries |
| Downside | Puts more than 3% and at most 10% below the index |
| Upside | Calls more than 3% and at most 10% above the index |

A strike can move between groups. This keeps economic distance from the current index broadly comparable, at the cost of changing the contracts under observation. The groups use spot moneyness. They do not match option deltas or control for the forward premium.

All 44,602 trades contribute index observations. For the IV analysis we remove 966 trades flagged as blocks or combination legs, then 559 further trades with nonpositive IV. The four expiries and three strike groups retain **18,006 trades** before minimum-count tests. Each eligible print receives equal weight. The results describe prices where trades occurred, with no information about unexecuted quotes or available depth.

## 2. How quickly did the shock spread?

The near-the-money term structure inverted. At midday the next-day option group traded 10.76 volatility points below December. In the interval containing the low it traded 47.27 points above December. The resulting **58.03-point swing** in the spread is larger than the entire baseline IV of any expiry in the study.

| Expiry in 2025 | Baseline IV | IV at 21:30 | Change, points | Trades at 21:30 | First rise ≥10 points | Usable intervals after baseline |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 11 Oct | 30.25% | 96.38% | +66.13 | 18 | 15:30 | 63 / 64 |
| 17 Oct | 35.86% | 66.52% | +30.66 | 23 | 21:30 | 57 / 64 |
| 31 Oct | 37.37% | 51.33% | +13.96 | 46 | 21:30 | 62 / 64 |
| 26 Dec | 41.01% | 49.11% | +8.10 | 15 | 21:45 | 42 / 64 |

The earliest ten-point crossing occurred six hours before the interval containing the low. The December crossing came one interval later than those of the two October Fridays. One interpretation is that traders revised near-term risk first. A second explanation follows directly from the threshold. A series with a smaller response takes longer to clear the same absolute hurdle, even if both series start moving together. December also lacks estimates for 22 intervals. Its first observed crossing at 21:45 rests on ten trades in **one** contract. These data cannot establish a fifteen-minute transmission lag.

The episode continued after the index rebounded. Between the intervals ending at 21:30 and 21:45, the median observed index recovered from USD 107,654 to USD 111,752, while near-the-money IV rose at all four expiries. By 06:00 the changes relative to midday were still +64.30, +14.33, +7.33 and +3.24 points in order of maturity. Only two hours remained to the first expiry. The changing horizon complicates any interpretation of persistence.

## 3. Why does the ranking reverse in variance terms?

An annualised quote puts a ten-hour and a two-month exposure on a common scale. A holder of the longer contract also bears uncertainty over many more days. To separate the effect of the quote from the passage of time, we compare two estimates of total implied variance over the **same remaining horizon**. We apply the current and reference IVs to the time left at the close of the event interval.

$$
\Delta w_e = T_e\left(\sigma_{e,21{:}30}^{2}-\sigma_{e,\mathrm{reference}}^{2}\right).
$$

Here $T_e$ uses calendar seconds remaining until [08:00 UTC expiry on a 365-day basis](https://support.deribit.com/hc/en-us/articles/31424939096093-Inverse-Options). Entering IV in percent gives squared percentage points.

| Expiry | Remaining days at 21:30 | Change in annualised IV, points | Change in total variance, %² |
| --- | ---: | ---: | ---: |
| 11 Oct | 0.44 | +66.13 | +10.04 |
| 17 Oct | 6.44 | +30.66 | +55.36 |
| 31 Oct | 20.44 | +13.96 | +69.33 |
| 26 Dec | 76.44 | +8.10 | +152.87 |

A short burst of extra uncertainty occupies a larger fraction of a short contract's life. Conversely, even a modest increase in the annualised quote can imply a large accumulated change over December's remaining 76 days. This calculation holds time fixed within each comparison. It is a transformation of near-the-money IV, distinct from a variance swap rate estimated across a full strip of strikes. The overlapping horizons also preclude adding the rows together.

## 4. Did puts become relatively more expensive?

We subtract the change in upside call IV from the change in downside put IV at the same expiry and time. A positive value means the downside group repriced more. A negative value can occur even while both groups become more expensive in volatility terms.

| Expiry | Put change at 21:30 | Call change at 21:30 | Difference at 21:30 | Difference at 21:45 |
| --- | ---: | ---: | ---: | ---: |
| 11 Oct | +90.48 | +80.99 | +9.49 | +97.43 |
| 17 Oct | +26.52 | +32.01 | −5.49 | +15.86 |
| 31 Oct | +28.23 | +27.59 | +0.65 | +7.86 |
| 26 Dec | — | +7.62 | — | — |

*All entries are volatility points. Differences use unrounded inputs. Only three December puts qualified in the baseline.*

The weekly comparison changes sign in fifteen minutes. A general rise in IV therefore gives limited information about how much extra investors paid for downside relative to upside exposure. The next-day put estimate at 21:30 rests on just six trades across two contracts. Differences in execution time, strike mix and bid–ask spreads can influence this measure. A stronger test would sample simultaneous two-sided quotes at matched deltas.

## 5. How sensitive is the result to measurement?

We repeat the comparison at the index low, changing one assumption at a time. The narrower band includes strikes within 1.5% of the index. The contract-weighted estimate first takes the median within each distinct strike, expiry and option type, then the median across those contracts. The longer interval includes the fifteen minutes immediately preceding the main interval.

| Near-the-money change, points | 11 Oct | 17 Oct | 31 Oct | 26 Dec |
| --- | ---: | ---: | ---: | ---: |
| Main specification | 66.13 | 30.66 | 13.96 | 8.10 |
| 30-minute intervals | 40.32 | 9.80 | 6.70 | 3.35 |
| Strikes within 1.5% | 52.72 | 23.01 | 11.68 | — |
| Equal weight per contract | 101.38 | 36.11 | 13.31 | 8.10 |

The maturity ordering survives wherever estimates exist. Its magnitude is fragile. Expanding the interval adds 248 next-day observations to the original 18, heavily weighting the minutes before the low. Giving each contract equal weight instead raises the estimated move by 35.25 points. Narrowing the band leaves only six December reference trades.

These are descriptive checks on one retrospectively selected crash. The trades share market conditions and sometimes represent repeated executions of the same contract. Treating them as independent replications would overstate precision. A follow-up study could fix the sampling rules across multiple sell-offs and compare them with equally active hours on days without large declines. That comparison would help distinguish an unusual sequence of repricing from ordinary differences in trading frequency.

## 6. Reproducing the study

Use Python 3.10 or later and `curl`. The analysis uses only the Python standard library.

```sh
git clone https://github.com/frsanzhar/bitcoin-options-crash.git
cd bitcoin-options-crash
python3 -m unittest -v
python3 study.py
```

Open `results/replay.html` in a browser to view the replay locally. Switch between **Trade IV**, **IV change** and **Variance change** to compare the three interpretations. The charts reveal observations up to the selected close. The axes and the shortcut to the low use the full episode, so this is a retrospective replay.

The first run downloads the archive from `history.deribit.com`. [fetch.py](fetch.py) requests ascending pages of up to 1,000 trades and rereads the final millisecond of a partial page to preserve simultaneous executions. It checks trade identifiers, timestamp ordering and the SHA-256 digest of the normalised CSV. Two independent downloads produced the same digest. Later runs use the local cache without network access. Running `python3 fetch.py` explicitly repeats the download. If the archive changes or becomes unavailable, the program stops instead of silently changing the sample.

[study.py](study.py) writes the browser replay from [player.html](player.html) and three CSV files. GitHub Pages serves the replay and its three aggregate tables from the `gh-pages` branch. The raw trade archive stays local. Viewing the demo requires no setup. Rebuilding it from a fresh checkout requires access to the historical endpoint.

| Local file | Contents |
| --- | --- |
| `data/trades.csv.gz` | Seven fields per transaction, including millisecond timestamps, trade IDs and exclusion flags |
| `results/replay.csv` | 864 interval, expiry and strike-group combinations with counts, IVs, index levels and variance changes |
| `results/spreads.csv` | 72 matched changes in the front-minus-December spread and each put-minus-call spread |
| `results/summary.csv` | 48 rows across four specifications, four expiries and three groups, including coverage, first crossing, peak and final change |

[Pagination tests](test_fetch.py) and [measurement tests](test_study.py) use small artificial examples and run offline. They check boundary inclusion, missing observations, minimum counts, weighting, timing and variance units. They cannot establish completeness of the exchange archive.
