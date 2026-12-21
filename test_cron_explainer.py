import unittest
from datetime import datetime
from cron_explainer import Cron

class TestCron(unittest.TestCase):
    def test_weekday_morning(self):
        cron = Cron("30 9 * * MON-FRI")
        runs = cron.next_runs(datetime(2026, 12, 21, 8, 0), 3)  # a Monday
        self.assertEqual([r.strftime("%Y-%m-%d %H:%M") for r in runs],
                         ["2026-12-21 09:30", "2026-12-22 09:30", "2026-12-23 09:30"])
    def test_step_and_range(self):
        cron = Cron("*/15 9-10 * * *")
        runs = cron.next_runs(datetime(2026, 12, 21, 9, 7), 3)
        self.assertEqual([r.strftime("%H:%M") for r in runs], ["09:15", "09:30", "09:45"])
    def test_dom_dow_or_rule(self):
        # 1st of month OR Monday: from Tue 22 Dec 2026, next is Mon 28 Dec
        cron = Cron("0 0 1 * MON")
        runs = cron.next_runs(datetime(2026, 12, 22), 2)
        self.assertEqual([r.strftime("%Y-%m-%d") for r in runs],
                         ["2026-12-28", "2027-01-01"])
    def test_sunday_as_7_and_names(self):
        self.assertTrue(Cron("0 12 * JAN 7").matches(datetime(2027, 1, 3, 12, 0)))
    def test_invalid(self):
        for bad in ["* * * *", "61 * * * *", "*/0 * * * *", "0 0 * FOO *"]:
            with self.assertRaises(ValueError):
                Cron(bad)

if __name__ == "__main__":
    unittest.main()
