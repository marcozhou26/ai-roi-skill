# Decision Record Contract

Create a compact record after a buy, trial, or renewal recommendation. Output it as JSON or Markdown frontmatter unless a specific storage system is available.

Required fields:

```json
{
  "record_type": "ai_investment_decision",
  "version": "1.0",
  "tool_name": "",
  "decision_stage": "evaluation",
  "decision": "buy|trial|delay|do_not_buy|renew|downgrade|cancel|replace",
  "user_type": "professional|business|other",
  "currency": "CNY",
  "cost": 0,
  "billing_cycle": "monthly|yearly|one_time",
  "evaluation_months": 12,
  "purchase_date": "YYYY-MM-DD",
  "renewal_or_review_date": "YYYY-MM-DD",
  "saved_hours_per_month_assumed": 0,
  "saved_days_per_month_assumed": 0,
  "tasks_per_month_assumed": 0,
  "before_days_per_task_assumed": null,
  "after_days_per_task_assumed": null,
  "hours_per_day_assumed": 8,
  "hourly_rate_assumed": 0,
  "monthly_income_target_assumed": null,
  "working_days_per_month_assumed": 20,
  "time_value_basis": "direct_hourly_rate|monthly_income_target|assistant_replacement|user_estimate",
  "incremental_revenue_per_month_assumed": 0,
  "benefit_certainty": "high|medium|low",
  "expected_benefit": 0,
  "investment": 0,
  "expected_leverage_ratio": 0,
  "core_workflow": "",
  "overlap_warning": "",
  "followup_status": "pending|completed|not_needed",
  "actual_saved_hours_per_month": null,
  "actual_incremental_revenue_per_month": null,
  "actual_leverage_ratio": null,
  "followup_decision": null,
  "notes": ""
}
```

Rules:

- Use one record per investment decision, not one record per tool forever.
- Keep assumption fields separate from actual fields.
- Preserve natural input when possible: if the user speaks in days, fill both `saved_days_per_month_assumed` and the converted `saved_hours_per_month_assumed`.
- If the user frames value as "how long tasks used to take vs now", preserve `tasks_per_month_assumed`, `before_days_per_task_assumed`, and `after_days_per_task_assumed`.
- When deriving hourly rate from a monthly income target, fill `monthly_income_target_assumed`, `working_days_per_month_assumed`, `hours_per_day_assumed`, and `time_value_basis`.
- If dates are unknown, leave them blank and ask before claiming a reminder exists.
- If the user wants persistent memory, write only through an approved memory, automation, or workspace artifact path.
