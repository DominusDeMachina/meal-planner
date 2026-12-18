"""CLI regression tests using only synthetic activity data."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "meal-planner" / "scripts"
DAY = "2026-03-02"
NEXT_DAY = "2026-03-03"


def record(unit="kcal", value="100", start="2026-03-02 12:00:00",
           end="2026-03-02 12:20:00", source="Test Watch", metric="ActiveEnergyBurned"):
    return (f'<Record type="HKQuantityTypeIdentifier{metric}" sourceName="{source}" '
            f'unit="{unit}" startDate="{start} +0200" endDate="{end} +0200" '
            f'value="{value}"/>')


class ImportTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def cli(self, name, path, *args, fail=False):
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / name), str(path),
             "--start", DAY, "--end", NEXT_DAY, *args],
            cwd=self.root, capture_output=True, text=True, timeout=15
        )
        if fail:
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(result.stdout)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("Test Watch", result.stdout)
        return json.loads(result.stdout)["days"]

    def apple(self, records, zipped=False):
        xml = f"<HealthData>{records}</HealthData>"
        if zipped:
            path = self.root / "sample.zip"
            with ZipFile(path, "w") as f:
                f.writestr("apple_health_export/export.xml", xml)
        else:
            path = self.root / "sample.xml"
            path.write_text(xml, encoding="utf-8")
        return self.cli("apple_activity.py", path)

    def test_energy_units(self):
        for unit, value in [("Cal", "100"), ("kcal", "100"), ("kJ", "418.4")]:
            with self.subTest(unit=unit):
                d = self.apple(record(unit, value), zipped=True)
                self.assertEqual(d[DAY]["S1"]["active_kcal"]["sum"], 100)
                self.assertEqual(d[NEXT_DAY], {})

    def test_lowercase_cal_does_not_count_as_kcal(self):
        data = self.apple(record("cal"))[DAY]["S1"]["active_kcal"]
        self.assertIsNone(data["sum"])
        self.assertIn("unsupported_unit", data["issues"])

    def test_steps_resting_and_active_are_separate(self):
        d = self.apple(record("Cal") + record("Cal", "300", metric="BasalEnergyBurned")
                       + record("count", "800", metric="StepCount"))
        self.assertEqual({k: v["sum"] for k, v in d[DAY]["S1"].items()},
                         {"steps": 800, "active_kcal": 100, "resting_kcal": 300})

    def test_sources_are_separate(self):
        d = self.apple(record() + record(source="Test Phone"))
        self.assertEqual(set(d[DAY]), {"S1", "S2"})

    def test_duplicates_are_unknown(self):
        data = self.apple(record() * 2)[DAY]["S1"]["active_kcal"]
        self.assertIsNone(data["sum"])
        self.assertIn("overlap_or_duplicate", data["issues"])

    def test_straddling_midnight_is_ambiguous(self):
        days = self.apple(record(start=DAY+" 23:30:00", end=NEXT_DAY+" 00:30:00"))
        for day in days.values():
            data = day["S1"]["active_kcal"]
            self.assertIsNone(data["sum"])
            self.assertIn("crosses_midnight", data["issues"])

    def test_exact_midnight_is_previous_day(self):
        d = self.apple(record(end=NEXT_DAY+" 00:00:00"))
        self.assertEqual(d[DAY]["S1"]["active_kcal"]["sum"], 100)
        self.assertEqual(d[NEXT_DAY], {})

    def test_csv_missing_days_are_unknown(self):
        path = self.root / "days.csv"
        path.write_text(f"Date,Steps,Energy\n{DAY},1000,4184\n", encoding="utf-8")
        d = self.cli("daily_activity.py", path, "--date", "Date", "--steps", "Steps",
                     "--total", "Energy", "--energy-unit", "kJ")
        self.assertEqual(d, {DAY: {"steps": 1000, "total_kcal": 1000}, NEXT_DAY: {}})

    def test_csv_duplicate_day_is_rejected(self):
        path = self.root / "days.csv"
        path.write_text(f"Date,Steps\n{DAY},12\n{DAY},13\n", encoding="utf-8")
        self.cli("daily_activity.py", path, "--date", "Date", "--steps", "Steps", fail=True)


if __name__ == "__main__":
    unittest.main()
