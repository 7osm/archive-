# BTC / 2022

**An archived market call, independently timestamped and reproduced from historical exchange data.**

`2022-05-03` · `BTCUSDT perpetual` · `15m` · `UTC`

[Original archive](https://web.archive.org/web/20220503085215/https://twitter.com/365Hussam/status/1521412064203390980) · [Historical dataset](https://github.com/bprovendier/NN-for-Sentiment-Analysis/blob/44643f6593141f07b587772b47f185da77c6805e/Code/Data/Twitter%20data/2022-05-03_10-00_BTC_twitter_data.csv#L394-L395) · [Reproduce the result](#reproduce)

![15-minute BTCUSDT chart with the original support zone, first test, and rebound peak](assets/market.png)

## The call

On 3 May 2022, my account [@365Hussam](https://x.com/365Hussam/status/1521412064203390980) identified a support zone on the 15-minute Bitcoin chart.

> For The Future 15 minute 38315 38278 is Strong Support  
> $BTC #BTC #BINANCE

I recovered the post in a publicly available sentiment-analysis dataset and reconstructed the subsequent price movement from Binance's historical exchange archives.

| Published zone | Archive lag | First test after archive | Low-to-peak rebound |
| :--- | :--- | :--- | :--- |
| 38,278–38,315 USDT | 57.768 s | 2 h 32 m 10 s | +0.9488% |

## Evidence

Three public sources establish the publication time, the text, and the subsequent market movement.

| Source | Verifiable record |
| :--- | :--- |
| **Internet Archive** | [Original Twitter page, 2022-05-03 08:52:15 UTC](https://web.archive.org/web/20220503085215/https://twitter.com/365Hussam/status/1521412064203390980) · [Raw archived page](https://web.archive.org/web/20220503085215id_/https://twitter.com/365Hussam/status/1521412064203390980) · [Capture index](https://web.archive.org/cdx/search/cdx?url=twitter.com%2F365Hussam%2Fstatus%2F1521412064203390980&output=json) |
| **GitHub** | [May 3 dataset record pinned to an original commit](https://github.com/bprovendier/NN-for-Sentiment-Analysis/blob/44643f6593141f07b587772b47f185da77c6805e/Code/Data/Twitter%20data/2022-05-03_10-00_BTC_twitter_data.csv#L394-L395) · [June 20, 2022 commit](https://github.com/bprovendier/NN-for-Sentiment-Analysis/commit/44643f6593141f07b587772b47f185da77c6805e) |
| **Binance** | [Aggregated trades (USD-M)](https://data.binance.vision/data/futures/um/daily/aggTrades/BTCUSDT/BTCUSDT-aggTrades-2022-05-03.zip) · [One-minute candles](https://data.binance.vision/data/futures/um/daily/klines/BTCUSDT/1m/BTCUSDT-1m-2022-05-03.zip) · [Data specification](https://github.com/binance/binance-public-data) |

The [source repository](https://github.com/bprovendier/NN-for-Sentiment-Analysis) describes the dataset as part of an Imperial College London final-year project exploring neural networks for cryptocurrency sentiment analysis. Inclusion in its dataset does not imply collaboration, endorsement, or an individual contribution to model accuracy.

## Timeline

All prices are USDT on Binance USD-M BTCUSDT perpetual futures. All timestamps are UTC on 3 May 2022.

| UTC | Price | Event |
| :--- | ---: | :--- |
| 02:41 | 38,315.10 | Earlier intraday low |
| 08:51:17.232 | 38,565.30 | Post published |
| 08:52:15 | — | Independent archive capture |
| 09:06:17.232 | 38,512.40 | 15 minutes after publication |
| 11:24:25.117 | 38,315.00 | First subsequent support touch |
| 11:24:33.097 | 38,250.00 | Local low, 28 USDT below the zone |
| 11:30:00 | 38,466.50 | Test candle closed above the zone |
| 12:00:27.916 | 38,612.90 | Rebound peak within an hour of first touch |
| 14:15:00 | 38,266.10 | First later 15-minute close below the zone |

## Reproduce

The verification CLI uses Python 3.9+ and the standard library. No dependencies or API credentials.

```bash
git clone https://github.com/7osm/archive-.git
cd archive-/2022/bitcoin-support
python3 verify.py --check
```

The verifier performs these checks in sequence.

```mermaid
flowchart TD
    A["Pinned CSV + Git blob hash"] --> C["Publication timestamp"]
    B["Wayback page + Memento timestamp"] --> C
    C --> F["Chronological comparison"]
    D["Binance trade ZIP + SHA-256"] --> F
    E["Binance candle ZIP + SHA-256"] --> F
    F --> G["evidence.json"]
```

- Decode the Snowflake post ID and compare it against the dataset timestamp.
- Validate the archived original page title and capture time.
- Validate both exchange ZIP downloads against their SHA-256 checksums.
- Find the first support contact, measure the following hour, and resample one-minute candles to 15 minutes.
- Compare the computed values with the committed [machine-readable results](evidence.json).

The run requires internet access to the three source services. Archive availability may change. A failed source or mismatched value produces an error.

Run the six offline unit tests with:

```bash
python3 -m unittest discover -s tests -v
```

| File | Purpose |
| :--- | :--- |
| [`verify.py`](verify.py) | Source verification and market-data reconstruction |
| [`evidence.json`](evidence.json) | Reproducible machine-readable results |
| [`tests/`](tests/) | Tests for hashing, timestamp processing, aggregation and event selection |
| [`assets/market.png`](assets/market.png) | Annotated historical candlestick chart |

## Interpretation

The posted zone captured a real initial price reaction. The upper boundary was almost identical to an earlier intraday low. The market did not reach the zone within 15 minutes of publication, briefly traded below it at the first test, and later closed a 15-minute candle below it.

This is a selected historical case. It demonstrates publication before the market event, but cannot establish predictive skill across unselected observations, a trading strategy's profitability, or a realized trading return. The post does not identify whether the intended venue was spot or futures; the reconstruction uses Binance perpetual futures. The archived page identifies the historical account, while proving control of that account is a separate identity question.

---

[← Archive index](../../README.md) · [@7osm](https://github.com/7osm)
