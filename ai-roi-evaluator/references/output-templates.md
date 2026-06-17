# Output Templates

## Evaluation Result

```text
结论：{buy/trial/delay/do_not_buy}。

杠杆倍数：{ratio}x
投入：{investment} {currency} / {evaluation_months} 个月
收益估算：{benefit_basis} = {expected_benefit} {currency}
时间口径：{saved_time_basis; include day-to-hour conversion when applicable}
确定性：{high/medium/low}

判断：
{one concise paragraph explaining the ratio plus certainty decision}

重叠提醒：
{name possible double counting, or say the estimate is conservative because overlapping items were excluded}

复盘安排：
{review date or reminder plan; do not say it has been created unless actually created}

决策记录：
{compact JSON or path to saved record when actually saved}
```

## Follow-Up Review

```text
结论：{renew/downgrade/cancel/pause/replace/keep_for_named_workflow}。

原假设：
- 预估收益：{expected_benefit} {currency}
- 预估杠杆：{expected_ratio}x
- 核心场景：{core_workflow}

实际结果：
- 实际收益：{actual_benefit} {currency}
- 实际杠杆：{actual_ratio}x
- 使用质量：{usage_quality}

判断：
{one concise paragraph explaining why the renewal decision follows from actual usage}

下一步：
{specific renewal, downgrade, cancellation, replacement, or next review action}
```

## Tone

- Use direct Chinese by default when the user writes Chinese.
- For small monthly purchases, avoid heavy corporate finance language.
- Make the recommendation feel usable in the moment: one decision, one reason, one next action.
