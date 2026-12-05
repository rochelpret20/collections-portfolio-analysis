import sqlite3
import unittest
from contextlib import closing

from analysis import SCHEMA, create_portfolio, segment_metrics


class RecoveryMetricsTest(unittest.TestCase):
    def test_cutoff_and_window_boundaries(self):
        with closing(sqlite3.connect(":memory:")) as db:
            db.executescript(SCHEMA)
            db.executemany(
                "INSERT INTO accounts VALUES (?, ?, ?, ?)",
                [
                    (1, "Credit card", "2026-09-20", 10_000),
                    (2, "Credit card", "2026-09-20", 10_000),
                    (3, "Credit card", "2026-09-30", 10_000),
                    (4, "Credit card", "2026-09-20", 10_000),
                ],
            )
            db.executemany(
                "INSERT INTO payments (account_id, paid_on, amount_cents) VALUES (?, ?, ?)",
                [
                    (1, "2026-09-30", 2_000),
                    (1, "2026-10-01", 1_000),
                    (1, "2026-10-30", 2_000),
                    (1, "2026-10-31", 4_000),
                    (2, "2026-09-30", 10_000),
                    (4, "2026-10-10", 12_000),
                ],
            )
            row, = segment_metrics(db)

        self.assertEqual(row["dpd_band"], "1-30")
        self.assertEqual(row["accounts"], 2)
        self.assertEqual(row["opening_cents"], 18_000)
        self.assertEqual(row["recovered_cents"], 13_000)
        self.assertAlmostEqual(row["recovery_rate"], 13 / 18)

    def test_default_seed_reconciles_to_the_documented_totals(self):
        with closing(sqlite3.connect(":memory:")) as db:
            create_portfolio(db)
            rows = segment_metrics(db)

        self.assertEqual(len(rows), 8)
        self.assertEqual(sum(row["accounts"] for row in rows), 1_115)
        self.assertEqual(sum(row["opening_cents"] for row in rows), 214_215_640)
        self.assertEqual(sum(row["recovered_cents"] for row in rows), 62_366_855)


if __name__ == "__main__":
    unittest.main()
