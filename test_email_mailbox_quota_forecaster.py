import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unittest
from main import days_until_full, load_mailboxes, verdict


def box(used, quota, growth):
    return {"mailbox": "a@x", "quota": quota, "used": used, "growth": growth,
            "percent": round(100 * used / quota)}


class TestEmailMailboxQuotaForecaster(unittest.TestCase):
    def test_full_when_at_quota(self):
        self.assertEqual(days_until_full(box(20480, 20480, 50)), 0)
        self.assertEqual(verdict(box(20480, 20480, 50))[0], "FULL")

    def test_over_quota_is_full(self):
        self.assertEqual(verdict(box(21000, 20480, 50))[0], "FULL")

    def test_stable_when_not_growing(self):
        self.assertIsNone(days_until_full(box(5120, 10240, 0)))
        self.assertEqual(verdict(box(5120, 10240, 0))[0], "STABLE")

    def test_days_rounded_up(self):
        self.assertEqual(days_until_full(box(0, 100, 30)), 4)

    def test_urgent_at_14_days(self):
        self.assertEqual(verdict(box(0, 1400, 100))[0], "URGENT")

    def test_watch_at_60_days(self):
        self.assertEqual(verdict(box(0, 6000, 100))[0], "WATCH")

    def test_ok_beyond_60_days(self):
        self.assertEqual(verdict(box(0, 6100, 100))[0], "OK")

    def test_invalid_row_skipped(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f.write("mailbox,quota_mb,used_mb,growth_mb_per_day\n"
                    "a@x,soon,100,10\nb@x,1000,100,10\n")
            path = f.name
        boxes, skipped = load_mailboxes(path)
        self.assertEqual(len(boxes), 1)
        self.assertEqual(skipped, 1)
        os.unlink(path)


if __name__ == "__main__":
    unittest.main()
