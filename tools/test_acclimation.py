"""Acclimation ramp maths: dims the program now, climbs back in daily steps."""
import importlib.util
from datetime import date
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "acclimation", ROOT / "custom_components/aipai_light/acclimation.py")
acc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(acc)

START = date(2026, 11, 30)


def day(n: int) -> date:
    return date.fromordinal(START.toordinal() + n)


class AcclimationTests(unittest.TestCase):
    def test_simons_example_50_to_40_back_in_14_days(self):
        ramp = acc.new_ramp(20, 14, START)
        peak = 50
        lamp = [acc.scale_levels([peak], acc.ramp_percent(ramp, day(n)))[0] for n in range(15)]
        self.assertEqual(lamp[0], 40)
        self.assertEqual(lamp[14], 50)
        self.assertEqual(lamp, sorted(lamp), "never gets darker on a later day")
        self.assertEqual(acc.ramp_percent(ramp, day(7)), 90)
        self.assertTrue(acc.is_complete(ramp, day(14)))
        self.assertFalse(acc.is_complete(ramp, day(13)))

    def test_steps_are_whole_days_and_linear(self):
        ramp = acc.new_ramp(40, 4, START)
        self.assertEqual([acc.ramp_percent(ramp, day(n)) for n in range(6)], [60, 70, 80, 90, 100, 100])
        self.assertEqual(acc.days_remaining(ramp, day(1)), 3)

    def test_program_points_are_copied_not_edited(self):
        points = [{"minute": 600, "levels": [50, 100, 0]}]
        scaled = acc.scale_points(points, 80)
        self.assertEqual(scaled[0]["levels"], [40, 80, 0])
        self.assertEqual(points[0]["levels"], [50, 100, 0])
        self.assertEqual(acc.scale_points(points, 100), points)

    def test_restart_restores_stored_ramp_and_legacy_weeks(self):
        stored = {"started": "2026-11-30", "start_pct": 80, "days": 14, "applied_pct": 84}
        self.assertEqual(acc.normalize(stored), stored)
        legacy = acc.normalize({"started": "2026-11-30", "start_pct": 40, "weeks": 2})
        self.assertEqual(legacy["days"], 14)
        self.assertIsNone(acc.normalize({"start_pct": 40}))
        self.assertIsNone(acc.normalize(None))

    def test_limits(self):
        self.assertEqual(acc.new_ramp(99, 14, START)["start_pct"], acc.MIN_START_PCT)
        self.assertEqual(acc.new_ramp(20, 0, START)["days"], 1)
        self.assertEqual(acc.ramp_percent(None, START), 100)
        self.assertEqual(acc.ramp_percent(acc.new_ramp(20, 14, day(1)), START), 80, "future start = start level")

    def test_snapshot_for_panel(self):
        snap = acc.snapshot(acc.new_ramp(20, 14, START), day(3))
        self.assertEqual((snap["day"], snap["days_remaining"], snap["ends"]), (3, 11, "2026-12-14"))


if __name__ == "__main__":
    unittest.main()
