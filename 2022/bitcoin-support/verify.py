#!/usr/bin/env python3
"""Reproduce a dated Bitcoin support call using independently archived sources.

Python 3.9+, standard library only. No account, API token or trading connection.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
from datetime import datetime, timezone
from decimal import Decimal
from email.utils import parsedate_to_datetime
from html import unescape
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
POST_ID = 1521412064203390980
TWITTER_EPOCH = 1288834974657
COMMIT = "44643f6593141f07b587772b47f185da77c6805e"
BLOB = "5fe0f073f5bbd022f49ea9e7446708a8a06ae8b9"
USERNAME = "365Hussam"
CAPTURE = "2022-05-03T08:52:15+00:00"
SOURCE = (
    "https://raw.githubusercontent.com/bprovendier/NN-for-Sentiment-Analysis/"
    f"{COMMIT}/Code/Data/Twitter%20data/2022-05-03_10-00_BTC_twitter_data.csv"
)
ARCHIVE = (
    "https://web.archive.org/web/20220503085215id_/"
    "https://twitter.com/365Hussam/status/1521412064203390980"
)
BASE = "https://data.binance.vision/data/futures/um/daily/"
TRADES = BASE + "aggTrades/BTCUSDT/BTCUSDT-aggTrades-2022-05-03.zip"
CANDLES = BASE + "klines/BTCUSDT/1m/BTCUSDT-1m-2022-05-03.zip"
LOWER = Decimal("38278")
UPPER = Decimal("38315")
MINUTE = 60_000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def snowflake_ms(post_id: int) -> int:
    return (post_id >> 22) + TWITTER_EPOCH


def utc(ms: int) -> str:
    return datetime.fromtimestamp(ms / 1000, timezone.utc).isoformat(timespec="milliseconds")


def blob_hash(content: bytes) -> str:
    prefix = b"blob " + str(len(content)).encode() + b"\x00"
    return hashlib.sha1(prefix + content).hexdigest()


def normalized(text: str) -> str:
    return " ".join(text.split())


def fetch(url: str) -> bytes:
    request = Request(url, headers={"User-Agent": "BTC historical case verifier"})
    with urlopen(request, timeout=90) as response:
        return response.read()


def verified_zip_rows(url: str):
    content = fetch(url)
    expected = fetch(url + ".CHECKSUM").split()[0].decode()
    actual = hashlib.sha256(content).hexdigest()
    require(actual == expected, f"SHA256 mismatch for {url}")
    with ZipFile(io.BytesIO(content)) as archive:
        with archive.open(archive.namelist()[0]) as stream:
            yield from csv.reader(io.TextIOWrapper(stream, encoding="utf-8"))


def check_dataset(content: bytes) -> str:
    require(blob_hash(content) == BLOB, "Pinned Git blob does not match")
    row = next(
        (r for r in csv.DictReader(io.StringIO(content.decode("utf-8")))
         if r["ID"] == str(POST_ID)), None
    )
    require(row is not None, "Post ID missing from dataset")
    date = datetime.strptime(row["Date"], "%a %b %d %H:%M:%S %z %Y")
    require(int(date.timestamp()) == snowflake_ms(POST_ID) // 1000,
            "CSV timestamp differs from Snowflake timestamp")
    require(row["Username"] == USERNAME, "Author mismatch")
    require("38315 38278" in row["Tweet Text"], "Unexpected support levels")
    return row["Tweet Text"].strip()


def check_archive(html: str, memento_datetime: str, tweet: str) -> int:
    captured = parsedate_to_datetime(memento_datetime)
    require(captured.isoformat() == CAPTURE, "Unexpected archive capture timestamp")
    match = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    require(match is not None, "Archived page title missing")
    title = unescape(match.group(1))
    require("Hussam on Twitter" in title and normalized(tweet) in normalized(title),
            "Archived page title does not match dataset text")
    return int(captured.timestamp()) * 1000


def verify_publication():
    tweet = check_dataset(fetch(SOURCE))
    request = Request(ARCHIVE, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=90) as response:
        capture_ms = check_archive(
            response.read().decode("utf-8", errors="replace"),
            response.headers["Memento-Datetime"],
            tweet,
        )
    return tweet, capture_ms


def parse_trades(rows):
    for row in rows:
        yield int(row[5]), Decimal(row[1])


def trade_stats(trades, start: int):
    end = start + 15 * MINUTE
    last_at_post = last_at_end = first_touch = first_below = None
    during, after = [], []
    previous_ms = None
    for ms, price in trades:
        require(previous_ms is None or ms >= previous_ms, "Trades are not time-ordered")
        previous_ms = ms
        if ms <= start:
            last_at_post = (ms, price)
        if start <= ms <= end:
            during.append(price)
        if ms <= end:
            last_at_end = (ms, price)
        if ms >= start and first_touch is None and price <= UPPER:
            first_touch = (ms, price)
        if first_touch:
            if first_below is None and price < LOWER:
                first_below = (ms, price)
            if ms <= first_touch[0] + 60 * MINUTE:
                after.append((ms, price))

    require(all((last_at_post, last_at_end, first_touch, first_below, during, after)),
            "Trade data do not cover the required case")
    low = min(after, key=lambda row: row[1])
    high = max((row for row in after if row[0] >= low[0]), key=lambda row: row[1])
    rebound = (high[1] / low[1] - 1) * 100

    def trade(row):
        return {"time_utc": utc(row[0]), "price_usdt": str(row[1])}

    return {
        "at_publication": trade(last_at_post),
        "after_15min": trade(last_at_end),
        "first_15min_range_usdt": [str(min(during)), str(max(during))],
        "first_touch": trade(first_touch),
        "first_below": trade(first_below),
        "first_hour_low": trade(low),
        "first_hour_peak_after_low": trade(high),
        "distance_below_lower_usdt": str(LOWER - low[1]),
        "rebound_pct": str(round(rebound, 4)),
        "delay_from_publication_seconds": str(Decimal(first_touch[0] - start) / 1000),
    }, first_touch[0]


def parse_candles(rows):
    return [(int(r[0]), *(Decimal(v) for v in r[1:5])) for r in rows]


def resample_15min(candles):
    require(len(candles) % 15 == 0, "Incomplete set of minute candles")
    for i in range(0, len(candles), 15):
        group = candles[i:i + 15]
        require(group[0][0] % (15 * MINUTE) == 0, "Unaligned candle group")
        require(all(row[0] == group[0][0] + k * MINUTE
                    for k, row in enumerate(group)), "Missing minute candle")
        yield (group[0][0], group[0][1], max(row[2] for row in group),
               min(row[3] for row in group), group[-1][4])


def candle_stats(candles, start, touch):
    morning = min((r for r in candles if r[0] + MINUTE <= start), key=lambda r: r[3])
    bars = list(resample_15min(candles))
    tested = next(r for r in bars if r[0] <= touch < r[0] + 15 * MINUTE)
    broken = next(r for r in bars if r[0] > tested[0] and r[4] < LOWER)
    return {
        "prior_intraday_low": {"time_utc": utc(morning[0]), "price_usdt": str(morning[3])},
        "test_candle_close": {
            "time_utc": utc(tested[0] + 15 * MINUTE), "price_usdt": str(tested[4])
        },
        "first_subsequent_15min_close_below": {
            "time_utc": utc(broken[0] + 15 * MINUTE), "price_usdt": str(broken[4])
        },
    }


def reproduce():
    tweet, capture = verify_publication()
    start = snowflake_ms(POST_ID)
    market, touch = trade_stats(parse_trades(verified_zip_rows(TRADES)), start)
    require(start <= capture < touch, "Archive timestamp does not precede market test")
    candles = parse_candles(verified_zip_rows(CANDLES))
    market.update(candle_stats(candles, start, touch))
    market["delay_from_archive_seconds"] = str(Decimal(touch - capture) / 1000)
    return {
        "case": "BTCUSDT perpetual / 2022-05-03",
        "timezone": "UTC",
        "post": {
            "id": str(POST_ID),
            "username": USERNAME,
            "text": tweet,
            "publication_utc": utc(start),
            "archive_capture_utc": utc(capture),
            "seconds_to_archive": str(Decimal(capture - start) / 1000),
            "support_usdt": [str(LOWER), str(UPPER)],
        },
        "sources": {
            "github_csv": SOURCE,
            "git_blob_sha1": BLOB,
            "wayback_original_page": ARCHIVE,
            "binance_aggregated_trades": TRADES,
            "binance_1min_candles": CANDLES,
        },
        "market": market,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Write the computed JSON to this path")
    parser.add_argument("--check", action="store_true", help="Compare against committed evidence.json")
    args = parser.parse_args()
    result = reproduce()
    if args.check:
        require(result == json.loads((ROOT / "evidence.json").read_text()), "Committed results differ")
    payload = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    print(payload, end="")


if __name__ == "__main__":
    main()
