#!/usr/bin/env python3
"""Create an importable calendar reminder for AI ROI follow-up review."""

from __future__ import annotations

import argparse
import calendar
import re
from datetime import date, datetime, timedelta
from pathlib import Path
from uuid import uuid4


def parse_date(value: str) -> date:
    return datetime.strptime(value, "%Y-%m-%d").date()


def add_months(source: date, months: int) -> date:
    month = source.month - 1 + months
    year = source.year + month // 12
    month = month % 12 + 1
    day = min(source.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def infer_due_date(purchase_date: date, billing_cycle: str, review_in_days: int) -> date:
    if billing_cycle == "monthly":
        return add_months(purchase_date, 1)
    if billing_cycle == "yearly":
        return add_months(purchase_date, 12)
    return purchase_date + timedelta(days=review_in_days)


def escape_ics_text(value: str) -> str:
    return (
        value.replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\n", "\\n")
    )


def safe_filename(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", value.strip()).strip("-")
    return cleaned or "ai-roi-review"


def build_ics(tool_name: str, review_date: date, due_date: date, assumptions: str) -> str:
    uid = f"{uuid4()}@ai-roi-evaluator"
    stamp = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    start = review_date.strftime("%Y%m%d")
    end = (review_date + timedelta(days=1)).strftime("%Y%m%d")
    summary = escape_ics_text(f"复盘 {tool_name} 的 AI 投资回报")
    description = escape_ics_text(
        "复盘四问：实际省了多少时间？实际增收多少？体验如何？是否有更便宜替代？\n"
        f"到期日：{due_date.isoformat()}\n"
        f"原假设：{assumptions or '未填写'}"
    )
    return "\n".join(
        [
            "BEGIN:VCALENDAR",
            "VERSION:2.0",
            "PRODID:-//ai-roi-evaluator//review reminder//CN",
            "CALSCALE:GREGORIAN",
            "BEGIN:VEVENT",
            f"UID:{uid}",
            f"DTSTAMP:{stamp}",
            f"DTSTART;VALUE=DATE:{start}",
            f"DTEND;VALUE=DATE:{end}",
            f"SUMMARY:{summary}",
            f"DESCRIPTION:{description}",
            "END:VEVENT",
            "END:VCALENDAR",
            "",
        ]
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tool-name", required=True)
    parser.add_argument("--purchase-date", type=parse_date, default=date.today())
    parser.add_argument("--billing-cycle", choices=["monthly", "yearly", "one_time"], required=True)
    parser.add_argument("--due-date", type=parse_date)
    parser.add_argument("--review-in-days", type=int, default=30)
    parser.add_argument("--days-before-due", type=int, default=3)
    parser.add_argument("--assumptions", default="")
    parser.add_argument("--output")
    args = parser.parse_args()

    if args.review_in_days <= 0:
        raise SystemExit("--review-in-days must be positive")
    if args.days_before_due < 0:
        raise SystemExit("--days-before-due must be non-negative")

    due_date = args.due_date or infer_due_date(
        args.purchase_date, args.billing_cycle, args.review_in_days
    )
    review_date = due_date - timedelta(days=args.days_before_due)
    ics = build_ics(args.tool_name, review_date, due_date, args.assumptions)

    if args.output:
        output = Path(args.output)
    else:
        output = Path(f"{safe_filename(args.tool_name)}-roi-review-{review_date.isoformat()}.ics")
    output.write_text(ics, encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
