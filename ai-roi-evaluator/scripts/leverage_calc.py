#!/usr/bin/env python3
"""Calculate AI investment leverage ratio and a simple recommendation."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass


BENCHMARKS = {
    "professional": (10.0, 20.0),
    "business": (5.0, 10.0),
    "other": (5.0, 10.0),
}


@dataclass
class Result:
    tool_name: str
    user_type: str
    currency: str
    billing_cycle: str
    evaluation_months: int
    saved_hours_per_month: float
    saved_days_per_month: float
    tasks_per_month: float
    before_days_per_task: float | None
    after_days_per_task: float | None
    hours_per_day: float
    hourly_rate: float
    monthly_income_target: float | None
    working_days_per_month: float
    time_value_basis: str
    incremental_revenue_per_month: float
    investment: float
    expected_benefit: float
    leverage_ratio: float | None
    lower_benchmark: float
    strong_benchmark: float
    certainty: str
    recommendation: str
    rationale: str
    benefit_basis: str
    time_normalization: str
    overlap_warning: str


def positive_float(value: str) -> float:
    parsed = float(value)
    if parsed < 0:
        raise argparse.ArgumentTypeError("value must be non-negative")
    return parsed


def annualized_investment(cost: float, billing_cycle: str, months: int) -> float:
    if billing_cycle == "monthly":
        return cost * months
    if billing_cycle == "yearly":
        return cost * (months / 12)
    return cost


def derived_saved_days(
    tasks_per_month: float,
    before_days_per_task: float | None,
    after_days_per_task: float | None,
) -> float:
    if before_days_per_task is None and after_days_per_task is None:
        return 0.0
    if before_days_per_task is None or after_days_per_task is None:
        raise SystemExit(
            "--before-days-per-task and --after-days-per-task must be provided together"
        )
    saved_days_per_task = before_days_per_task - after_days_per_task
    if saved_days_per_task < 0:
        raise SystemExit("--after-days-per-task cannot be greater than --before-days-per-task")
    return tasks_per_month * saved_days_per_task


def monthly_saved_hours(
    saved_hours: float,
    saved_days: float,
    task_derived_days: float,
    hours_per_day: float,
) -> float:
    return saved_hours + (saved_days + task_derived_days) * hours_per_day


def effective_hourly_rate(
    hourly_rate: float,
    monthly_income_target: float | None,
    working_days_per_month: float,
    hours_per_day: float,
) -> tuple[float, str]:
    if hourly_rate > 0:
        return hourly_rate, "direct_hourly_rate"
    if monthly_income_target is not None:
        return (
            monthly_income_target / working_days_per_month / hours_per_day,
            "monthly_income_target",
        )
    return hourly_rate, "user_estimate"


def recommend(ratio: float | None, lower: float, strong: float, certainty: str) -> tuple[str, str]:
    if ratio is None:
        return (
            "insufficient_data",
            "Investment is zero or missing, so leverage cannot be calculated.",
        )
    if ratio >= strong:
        return (
            "buy",
            f"Leverage is above the strong benchmark of {strong:g}x.",
        )
    if ratio >= lower:
        return (
            "buy",
            f"Leverage is above the lower benchmark of {lower:g}x.",
        )
    if certainty == "high":
        return (
            "trial_or_buy_with_review",
            "Leverage is below benchmark, but benefit certainty is high enough to justify a time-boxed purchase.",
        )
    if certainty == "medium":
        return (
            "trial_or_delay",
            "Leverage is below benchmark and certainty is medium, so a monthly trial, cheaper tier, or delayed purchase is safer.",
        )
    return (
        "do_not_buy_yet",
        "Leverage is below benchmark and certainty is low; define one real workflow before buying.",
    )


def build_result(args: argparse.Namespace) -> Result:
    lower, strong = BENCHMARKS[args.user_type]
    investment = annualized_investment(args.cost, args.billing_cycle, args.evaluation_months)
    task_derived_days = derived_saved_days(
        args.tasks_per_month,
        args.before_days_per_task,
        args.after_days_per_task,
    )
    saved_hours = monthly_saved_hours(
        args.saved_hours_per_month,
        args.saved_days_per_month,
        task_derived_days,
        args.hours_per_day,
    )
    hourly_rate, time_value_basis = effective_hourly_rate(
        args.hourly_rate,
        args.monthly_income_target,
        args.working_days_per_month,
        args.hours_per_day,
    )
    monthly_benefit = (
        saved_hours * hourly_rate
        + args.incremental_revenue_per_month
    )
    expected_benefit = monthly_benefit * args.evaluation_months
    ratio = None if investment == 0 else expected_benefit / investment
    recommendation, rationale = recommend(ratio, lower, strong, args.certainty)
    overlap_warning = (
        "Check for double counting: time saved, revenue lift, avoided loss, and replacement cost may describe the same benefit."
    )
    benefit_basis = (
        f"{saved_hours:g} saved hours/month * {hourly_rate:g} {args.currency}/hour"
        f" + {args.incremental_revenue_per_month:g} {args.currency}/month incremental revenue"
    )
    total_saved_days = args.saved_days_per_month + task_derived_days
    if task_derived_days:
        time_normalization = (
            f"{args.tasks_per_month:g} tasks/month * "
            f"({args.before_days_per_task:g} before days - {args.after_days_per_task:g} after days)"
            f" = {task_derived_days:g} saved days/month; "
            f"plus {args.saved_days_per_month:g} direct saved days/month and "
            f"{args.saved_hours_per_month:g} direct saved hours/month; "
            f"{total_saved_days:g} days * {args.hours_per_day:g} hours/day"
            f" + {args.saved_hours_per_month:g} hours = {saved_hours:g} saved hours/month"
        )
    elif args.saved_days_per_month:
        time_normalization = (
            f"{args.saved_days_per_month:g} saved days/month * {args.hours_per_day:g} hours/day"
            f" + {args.saved_hours_per_month:g} direct saved hours/month"
            f" = {saved_hours:g} saved hours/month"
        )
    else:
        time_normalization = f"{saved_hours:g} direct saved hours/month"
    return Result(
        tool_name=args.tool_name,
        user_type=args.user_type,
        currency=args.currency,
        billing_cycle=args.billing_cycle,
        evaluation_months=args.evaluation_months,
        saved_hours_per_month=round(saved_hours, 2),
        saved_days_per_month=round(total_saved_days, 2),
        tasks_per_month=round(args.tasks_per_month, 2),
        before_days_per_task=None if args.before_days_per_task is None else round(args.before_days_per_task, 2),
        after_days_per_task=None if args.after_days_per_task is None else round(args.after_days_per_task, 2),
        hours_per_day=round(args.hours_per_day, 2),
        hourly_rate=round(hourly_rate, 2),
        monthly_income_target=None if args.monthly_income_target is None else round(args.monthly_income_target, 2),
        working_days_per_month=round(args.working_days_per_month, 2),
        time_value_basis=time_value_basis,
        incremental_revenue_per_month=round(args.incremental_revenue_per_month, 2),
        investment=round(investment, 2),
        expected_benefit=round(expected_benefit, 2),
        leverage_ratio=None if ratio is None else round(ratio, 2),
        lower_benchmark=lower,
        strong_benchmark=strong,
        certainty=args.certainty,
        recommendation=recommendation,
        rationale=rationale,
        benefit_basis=benefit_basis,
        time_normalization=time_normalization,
        overlap_warning=overlap_warning,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tool-name", required=True)
    parser.add_argument("--user-type", choices=sorted(BENCHMARKS), default="professional")
    parser.add_argument("--currency", default="CNY")
    parser.add_argument("--cost", type=positive_float, required=True)
    parser.add_argument("--billing-cycle", choices=["monthly", "yearly", "one_time"], required=True)
    parser.add_argument("--evaluation-months", type=int, default=12)
    parser.add_argument("--saved-hours-per-month", type=positive_float, default=0)
    parser.add_argument("--saved-days-per-month", type=positive_float, default=0)
    parser.add_argument("--tasks-per-month", type=positive_float, default=0)
    parser.add_argument("--before-days-per-task", type=positive_float)
    parser.add_argument("--after-days-per-task", type=positive_float)
    parser.add_argument("--hours-per-day", type=positive_float, default=8)
    parser.add_argument("--hourly-rate", type=positive_float, default=0)
    parser.add_argument("--monthly-income-target", type=positive_float)
    parser.add_argument("--working-days-per-month", type=positive_float, default=20)
    parser.add_argument("--incremental-revenue-per-month", type=positive_float, default=0)
    parser.add_argument("--certainty", choices=["high", "medium", "low"], default="medium")
    parser.add_argument("--format", choices=["json", "text"], default="json")
    args = parser.parse_args()

    if args.evaluation_months <= 0:
        raise SystemExit("--evaluation-months must be positive")
    if args.hours_per_day <= 0:
        raise SystemExit("--hours-per-day must be positive")
    if args.working_days_per_month <= 0:
        raise SystemExit("--working-days-per-month must be positive")

    result = build_result(args)
    if args.format == "json":
        print(json.dumps(asdict(result), ensure_ascii=False, indent=2))
        return

    ratio_text = "N/A" if result.leverage_ratio is None else f"{result.leverage_ratio:g}x"
    print(f"{result.tool_name}: {ratio_text} -> {result.recommendation}")
    print(result.rationale)
    print(result.time_normalization)
    print(result.overlap_warning)


if __name__ == "__main__":
    main()
