# I accidentally became research data

`03 May 2022` · `@365Hussam` · `Age 18`

In 2022, I was posting Bitcoin chart levels on Twitter. Four years later, I found one of those tweets in the public dataset of an [Imperial College London final-year project](https://github.com/bprovendier/NN-for-Sentiment-Analysis) on cryptocurrency sentiment analysis using neural networks.

My academic cameo: a CSV entry.

> For The Future 15 minute 38315 38278 is Strong Support  
> $BTC #BTC #BINANCE

The funny part? Bitcoin actually bounced near my support zone later that day.

**Research credentials:** row `98` in someone's Twitter dataset.

## Receipts

- [My tweet in the project's dataset](https://github.com/bprovendier/NN-for-Sentiment-Analysis/blob/44643f6593141f07b587772b47f185da77c6805e/Code/Data/Twitter%20data/2022-05-03_10-00_BTC_twitter_data.csv#L394-L395)
- [The original project](https://github.com/bprovendier/NN-for-Sentiment-Analysis)
- [Wayback Machine capture, 58 seconds after the tweet](https://web.archive.org/web/20220503085215/https://twitter.com/365Hussam/status/1521412064203390980)

<details>
<summary>For the curious: did the price really bounce?</summary>

The first test came 2 hours and 33 minutes after the post. Binance BTCUSDT futures briefly traded below the zone and then rebounded approximately 0.95% from the local low. The support was broken later that day.

[Historical chart](assets/market.png) · [Raw results](evidence.json) · [Verification script](verify.py)

Run `python3 verify.py --check` from this directory to reproduce the results with Python and publicly available data.

This is a single historical example. The documented research connection is inclusion in the public dataset.

</details>

---

[← Archive index](../../README.md)
