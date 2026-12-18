#!/usr/bin/env python3
"""Generate a dated build log from a small JSON plan."""
from __future__ import annotations
import argparse
import json
from datetime import date
from pathlib import Path


def load_plan(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    def nonempty_string(value: object) -> bool:
        return isinstance(value, str) and bool(value.strip())

    if not isinstance(data, dict) or not nonempty_string(data.get("project")) or not isinstance(data.get("milestones"), list):
        raise ValueError("plan must contain a nonempty project name and a milestones list")
    for field in ("summary", "next"):
        if field in data and not isinstance(data[field], str):
            raise ValueError(f"{field} must be a string")
    for index, item in enumerate(data["milestones"], 1):
        if not isinstance(item, dict) or not nonempty_string(item.get("date")) or not nonempty_string(item.get("title")) or not isinstance(item.get("done"), bool):
            raise ValueError(f"milestone {index} needs date, title, and boolean done")
        if "detail" in item and not isinstance(item["detail"], str):
            raise ValueError(f"milestone {index} detail must be a string")
        try:
            parsed = date.fromisoformat(item["date"])
            if parsed.isoformat() != item["date"]:
                raise ValueError("noncanonical date")
        except ValueError:
            raise ValueError(f"milestone {index} date must be YYYY-MM-DD") from None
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
    try:
        if args.today and date.fromisoformat(args.today).isoformat() != args.today:
            raise ValueError("--today must be YYYY-MM-DD")
        output = render(load_plan(args.plan), args.today)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(f"wrote {args.output}")


if __name__ == "__main__":
    main()

