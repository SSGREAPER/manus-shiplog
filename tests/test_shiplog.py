import json
import unittest
from pathlib import Path
import sys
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
        p = Path("/tmp/shiplog-bad.json")
        p.write_text(json.dumps({"project": "Demo"}))
        with self.assertRaises(ValueError):
            load_plan(p)

    def test_load_plan_accepts_false_done_status(self):
        p = Path("/tmp/shiplog-valid.json")
        p.write_text(json.dumps({"project": "Demo", "milestones": [
            {"date": "2026-12-18", "title": "Next", "done": False}
        ]}))
        self.assertIs(load_plan(p)["milestones"][0]["done"], False)
