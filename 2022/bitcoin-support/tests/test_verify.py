import unittest
from decimal import Decimal as D
from verify import (
    check_archive, parse_trades, resample_15min, snowflake_ms,
    trade_stats, POST_ID, MINUTE, BLOB, blob_hash,
)


class VerificationTests(unittest.TestCase):
    def test_snowflake(self):
        self.assertEqual(snowflake_ms(POST_ID), 1651567877232)

    def test_archive_date_and_text(self):
        tweet = "For The Future 15 minute 38315 38278 is Strong Support\n$BTC #BTC #BINANCE"
        page = "<title>Hussam on Twitter: &quot;" + tweet + "&quot;</title>"
        date = "Tue, 03 May 2022 08:52:15 GMT"
        self.assertEqual(check_archive(page, date, tweet), 1651567935000)
        with self.assertRaises(ValueError):
            check_archive(page, "Wed, 04 May 2022 08:52:15 GMT", tweet)
        with self.assertRaises(ValueError):
            check_archive("<title>Different text</title>", date, tweet)

    def test_git_blob_format(self):
        self.assertEqual(blob_hash(b""), "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391")

    def test_aggregate_trade_columns(self):
        self.assertEqual(list(parse_trades([
            ["100", "38315.00", "0.04", "1", "1", "1651577065117", "true"]
        ])), [(1651577065117, D("38315.00"))])

    def test_candles(self):
        rows = [(i * MINUTE, D(100+i), D(102+i), D(99+i), D(101+i)) for i in range(15)]
        self.assertEqual(list(resample_15min(rows)), [(0,D(100),D(116),D(99),D(115))])
        with self.assertRaises(ValueError):
            list(resample_15min(rows[:14]))
        broken = rows.copy()
        broken[2] = (0, *rows[2][1:])
        with self.assertRaises(ValueError):
            list(resample_15min(broken))

    def test_market_rules(self):
        t = snowflake_ms(POST_ID)
        rows = [
            (t-1,D("38565.30")),
            (t,D("38565.30")),
            (t+15*MINUTE,D("38512.40")),
            (t+120*MINUTE,D("38315.00")),
            (t+121*MINUTE,D("38250.00")),
            (t+130*MINUTE,D("38612.90")),
            (t+181*MINUTE,D("39000.00")),  # outside the initial test's one-hour window
        ]
        result, touch = trade_stats(rows,t)
        self.assertEqual(touch,t+120*MINUTE)
        self.assertEqual(result["rebound_pct"],"0.9488")
        self.assertEqual(result["first_15min_range_usdt"],["38512.40","38565.30"])
        self.assertEqual(result["distance_below_lower_usdt"],"28.00")


if __name__ == "__main__":
    unittest.main()
