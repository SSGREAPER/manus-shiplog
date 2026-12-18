import json
import unittest
from pathlib import Path
import sys
import subprocess
from tempfile import TemporaryDirectory
sys.path.insert(0, str(Path(__file__).parents[1]))
from shiplog import load_plan, render


class ShiplogTests(unittest.TestCase):
    def test_render_is_sorted_and_marks_done(self):
        plan = {"project": "Demo", "milestones": [
            {"date": "2026-12-20", "title": "Later", "done": False},
            {"date": "2026-12-18", "title": "First", "done": True}
        ]}
        text = render(plan, "2026-12-18")
        self.assertLess(text.index("First"), text.index("Later"))
        self.assertIn("- [x] **2026-12-18**", text)
        self.assertIn("- [ ] **2026-12-20**", text)

    def test_load_plan_rejects_missing_milestones(self):
        with TemporaryDirectory() as directory:
            p = Path(directory) / "plan.json"
            p.write_text(json.dumps({"project": "Demo"}))
            with self.assertRaises(ValueError):
                load_plan(p)

    def test_load_plan_accepts_false_done_status(self):
        with TemporaryDirectory() as directory:
            p = Path(directory) / "plan.json"
            p.write_text(json.dumps({"project": "Demo", "milestones": [
                {"date": "2026-12-18", "title": "Next", "done": False}
            ]}))
            self.assertIs(load_plan(p)["milestones"][0]["done"], False)


    def test_invalid_milestones_raise_value_error(self):
        valid = {"date": "2026-12-18", "title": "Next", "done": False}
        for item in (None, 1, {}, dict(valid, date="2026-02-30"),
                     dict(valid, date="20261218"), dict(valid, done=1),
                     dict(valid, title=" "), dict(valid, detail=[])):
            with self.subTest(item=item), TemporaryDirectory() as directory:
                p = Path(directory) / "plan.json"
                p.write_text(json.dumps({"project": "Demo", "milestones": [item]}))
                with self.assertRaises(ValueError):
                    load_plan(p)

    def test_invalid_optional_text(self):
        for key in ("summary", "next", "project"):
            with self.subTest(key=key), TemporaryDirectory() as directory:
                p = Path(directory) / "plan.json"
                plan = {"project": "Demo", "milestones": [], key: []}
                p.write_text(json.dumps(plan))
                with self.assertRaises(ValueError):
                    load_plan(p)

    def test_cli_creates_nested_output(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            plan = root / "plan.json"
            plan.write_text(json.dumps({"project": "Demo", "milestones": []}))
            output = root / "docs" / "build-log.md"
            result = subprocess.run([sys.executable, str(Path(__file__).parents[1] / "shiplog.py"),
                                     str(plan), "-o", str(output), "--today", "2026-12-18"],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Generated: 2026-12-18", output.read_text())

    def test_cli_reports_invalid_input_without_traceback(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            plan = root / "bad.json"
            plan.write_text('{"project":"Demo","milestones":[null]}')
            output = root / "result.md"
            result = subprocess.run([sys.executable, str(Path(__file__).parents[1] / "shiplog.py"),
                                     str(plan), "-o", str(output)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn("milestone 1", result.stderr)
            self.assertNotIn("Traceback", result.stderr)
            self.assertFalse(output.exists())
