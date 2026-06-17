---
name: ai-roi-evaluator
description: Assess AI tool and subscription ROI with leverage ratio, certainty checks, overlap warnings, renewal review, and reminder handoff. Use when the user asks whether an AI tool, AI course add-on, software subscription, API plan, or automation expense is worth buying, renewing, downgrading, cancelling, or reviewing; when calculating ROI, payback, time saved, revenue lift, or cost justification for AI spending; or when creating a follow-up review plan before a subscription renews.
---

# AI ROI Evaluator

## Purpose

Help the user make a low-friction AI spending decision and preserve enough assumptions for a later renewal review. Treat the skill as a decision aid, not a precise financial model.

Core formula:

```text
leverage_ratio = expected_benefit / investment
expected_benefit = saved_hours * hourly_rate + incremental_revenue
saved_hours can be entered directly or derived from saved_days * hours_per_day
saved_days can be entered directly or derived from tasks_per_month * (before_days_per_task - after_days_per_task)
```

Use one skill with two modes:

- `evaluation`: before purchase or renewal, decide buy, trial, delay, downgrade, or cancel.
- `followup`: near renewal or after usage, compare original assumptions with actual results and decide renew, downgrade, or cancel.

## Operating Boundaries

- Do not claim a background reminder, push notification, calendar event, or memory write has happened unless an available tool actually performed it.
- By default, produce a decision record plus reminder plan. If filesystem access is available, use `scripts/create_review_ics.py` to create an `.ics` reminder file.
- Persist long-term records only when the user asks for it or the active environment provides an approved memory or automation workflow.
- Keep the experience fast. Ask only for missing values that change the decision.
- Warn about double counting. Time savings, loss reduction, and revenue lift often overlap.

## Evaluation Workflow

1. Identify the mode. If the user asks "worth buying", "要不要买", "值不值", "续不续费", or gives a new price, use `evaluation`.
2. Collect the smallest sufficient input set:
   - tool name;
   - user type: `professional`, `business`, or `other`;
   - cost and billing cycle;
   - expected saved time per month in hours or days, plus hourly rate or a basis for deriving time value;
   - expected incremental revenue per month if there is a separate revenue effect;
   - benefit certainty: `high`, `medium`, or `low`.
3. Normalize natural time statements before calculating:
   - If the user gives hours, use `--saved-hours-per-month`.
   - If the user gives days or workdays, use `--saved-days-per-month` and `--hours-per-day`.
   - If the user says "原来两三天，现在半天到一天", use `--tasks-per-month`, `--before-days-per-task`, and `--after-days-per-task`; estimate midpoint values only after saying the assumption.
   - If the user gives a monthly income target instead of hourly rate, use `--monthly-income-target`; default to 20 working days and 8 hours per day when the user accepts a quick estimate.
4. If key numbers are missing, ask one concise question. If the user wants speed, make labeled assumptions and keep going.
5. Run `scripts/leverage_calc.py` for deterministic math whenever numeric inputs are available.
6. Compare the result with `references/benchmarks.md`.
7. Apply the two-axis decision rule:
   - above the lower benchmark: recommend buy or renew;
   - below benchmark with high certainty: recommend buy/trial with a review date;
   - below benchmark with medium certainty: recommend a short trial, cheaper tier, or delayed purchase;
   - below benchmark with low certainty: recommend not buying yet.
8. Output using `references/output-templates.md`.
9. If the recommendation is buy, trial, or renew, generate a decision record using `references/data-contract.md` and a review reminder plan.

## Follow-Up Workflow

1. Use `followup` when the user asks to review a purchase, renewal, subscription, or actual ROI.
2. Load the prior decision record if supplied. If none exists, reconstruct the original assumptions briefly and mark them as inferred.
3. Collect actual saved hours, actual incremental revenue, actual cost, usage friction, and available cheaper alternatives.
4. Run `scripts/leverage_calc.py` with actual values.
5. Compare assumed vs actual benefit. Judge whether the tool created a durable capability, a one-time novelty, or a zombie subscription.
6. Recommend one of: renew, renew at lower tier, keep only for a named workflow, pause, cancel, or replace.
7. Output using the follow-up template in `references/output-templates.md`.

## Scripts

Use the scripts as deterministic helpers, not as the whole user experience.

Calculate leverage:

```bash
python3 scripts/leverage_calc.py --tool-name "ChatGPT Plus" --user-type professional --cost 20 --billing-cycle monthly --saved-hours-per-month 3 --hourly-rate 100 --incremental-revenue-per-month 0 --currency USD --certainty high
```

Calculate leverage from saved workdays:

```bash
python3 scripts/leverage_calc.py --tool-name "Perplexity Max" --user-type business --cost 1440 --billing-cycle monthly --saved-days-per-month 14 --hours-per-day 8 --hourly-rate 312.5 --currency CNY --certainty medium
```

Calculate leverage from before/after task duration and monthly income target:

```bash
python3 scripts/leverage_calc.py --tool-name "Perplexity Max" --user-type business --cost 1440 --billing-cycle monthly --tasks-per-month 8 --before-days-per-task 2.5 --after-days-per-task 0.75 --monthly-income-target 50000 --working-days-per-month 20 --hours-per-day 8 --currency CNY --certainty medium
```

Create an importable review reminder:

```bash
python3 scripts/create_review_ics.py --tool-name "ChatGPT Plus" --purchase-date 2026-06-17 --billing-cycle monthly --assumptions "每月省 3 小时，时薪 100 USD"
```

## Reference Files

- Read `references/benchmarks.md` for threshold and certainty rules.
- Read `references/data-contract.md` when creating or updating a decision record.
- Read `references/output-templates.md` before writing user-facing reports.
- Read `references/review-method.md` for renewal review questions and decision rules.

## Quality Bar

- The answer must contain one clear recommendation, not only a calculation.
- The answer must show the ratio, investment, benefit basis, and certainty.
- The answer must show time normalization when time was entered in days or inferred from "before vs after" task duration.
- The answer must include the overlap warning when benefits combine time, revenue, or loss reduction.
- The answer must include a follow-up date or review trigger whenever the recommendation involves buying, trialing, or renewing.
- The answer must not over-professionalize a small purchase. For low-cost tools, the value is often decision speed and behavior change.
