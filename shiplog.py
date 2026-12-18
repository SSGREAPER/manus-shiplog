#!/usr/bin/env python3
"""Generate a dated build log from a small JSON plan."""
from __future__ import annotations
import argparse, json
from datetime import date
from pathlib import Path


def load_plan(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not data.get("project") or not isinstance(data.get("milestones"), list):
        raise ValueError("plan must contain project and milestones")
    for item in data["milestones"]:
        if not item.get("date") or not item.get("title") or not isinstance(item.get("done"), bool):
            raise ValueError("each milestone needs date, title, and done")
    return data


def render(plan: dict, today: str | None = None) -> str:
    today = today or date.today().isoformat()
    lines = [f"# {plan['project']} build log", "", f"Generated: {today}", ""]
    if plan.get("summary"):
        lines += [plan["summary"], ""]
    lines += ["## Milestones", ""]
    for item in sorted(plan["milestones"], key=lambda x: x["date"]):
        mark = "x" if item["done"] else " "
        detail = f" — {item['detail']}" if item.get("detail") else ""
        lines.append(f"- [{mark}] **{item['date']}** — {item['title']}{detail}")
    lines += ["", "## Next update", "", plan.get("next", "Add the next shipped result and its date.")]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Turn a JSON milestone plan into a Markdown build log.")
    parser.add_argument("plan", type=Path, help="Path to a JSON plan")
    parser.add_argument("-o", "--output", type=Path, default=Path("BUILD_LOG.md"))
    parser.add_argument("--today", help="Override generated date for reproducible output")
    args = parser.parse_args()
    output = render(load_plan(args.plan), args.today)
    args.output.write_text(output, encoding="utf-8")
    print(f"wrote {args.output}")


if __name__ == "__main__":
    main()
