# Savings and ROI Model

## Contents

1. Financial classes
2. Core equations
3. Enterprise input basis
4. ROI equations
5. Assumption hierarchy
6. Sensitivity
7. Automation time
8. Revenue claims
9. Confidence language

## Financial classes

Keep these separate:

- **Recovered capacity:** employee time made available for higher-value work.
- **Cash savings:** an actual reduction in payroll, contractor, software, storage, postage or other spend.
- **Cost avoidance:** a future hire, overtime, penalty, vendor charge or expansion cost that can be avoided.
- **Revenue opportunity:** incremental contribution margin from improved conversion, retention, throughput or availability.
- **Risk reduction:** reduced error, delay, compliance exposure or missing evidence; quantify only with defensible incident data.

Never call all recovered capacity “savings.” Capacity becomes cash only when management can remove or avoid spend.

When no payroll, overtime, contractor, rework, license or avoided-hire reduction is verified, report confirmed cash savings as `$0 pending validation` even if the capacity opportunity is large.

## Core equations

For each workflow:

```text
manual_hours = annual_volume × manual_minutes ÷ 60
managed_hours = annual_volume × managed_minutes ÷ 60
recovered_hours = annual_volume × (manual_minutes - managed_minutes) ÷ 60
capacity_value_low = recovered_hours × loaded_rate_low
capacity_value_high = recovered_hours × loaded_rate_high
handoffs_removed = annual_volume × (manual_handoffs - managed_handoffs)
```

For a role-level claim:

```text
hours_per_role_per_week =
  total_recovered_hours ÷ affected_roles ÷ operating_weeks
```

Do not state “2–3 hours per FTE” unless this equation supports it for the defined affected roles.

## Enterprise input basis

Set `assurance_tier` to `enterprise` or `public-sector` in the savings model. For every workflow include:

- evidence IDs;
- human owner;
- financial class;
- volume basis;
- manual-time basis;
- managed-time basis;
- exception rate when known;
- low/base/high sensitivity when inputs are not client-verified.

Managed-time basis must state that human review, exceptions, approval and quality checks are included. Use `assets/templates/savings-model.enterprise.example.json`.

## ROI equations

```text
gross_benefit =
  validated_cash_savings
  + validated_cost_avoidance
  + recognized_capacity_value
  + validated_incremental_margin

year_1_net_benefit =
  gross_benefit - implementation_cost - recurring_cost

roi_percent =
  year_1_net_benefit ÷ (implementation_cost + recurring_cost) × 100

payback_months =
  (implementation_cost + recurring_cost) ÷ monthly_gross_benefit
```

If capacity value is included in ROI, label it. Also show a cash-only view when possible.

## Assumption hierarchy

Use inputs in this order:

1. measured client time study;
2. client-reported volume and labor rate;
3. public company operational metric;
4. named industry benchmark;
5. transparent scenario assumption.

Never disguise level 5 as level 1.

## Sensitivity

For unverified inputs, model low/base/high:

- low: lower volume, smaller time reduction, higher exception rate;
- base: most defensible central scenario;
- high: plausible upside, never used as the headline without validation.

Use the low or base case for the executive headline. Put the full range on the evidence sheet.

In JSON, retain base values in `annual_volume`, `manual_minutes` and `managed_minutes`, then add:

```json
{
  "sensitivity": {
    "low": {
      "annual_volume": 350,
      "manual_minutes": 120,
      "managed_minutes": 35
    },
    "high": {
      "annual_volume": 650,
      "manual_minutes": 165,
      "managed_minutes": 20
    }
  }
}
```

The calculator treats the low and high objects as complete scenario endpoints and validates that low recovered hours do not exceed high recovered hours.

## Automation time

Managed minutes must include:

- human review;
- exceptions;
- rework;
- approval;
- quality checks;
- residual data entry;
- system latency only when it consumes staff time.

Do not model a process as zero minutes merely because the happy path is automated.

## Revenue claims

Require:

- affected volume;
- baseline conversion/retention/availability;
- plausible delta;
- contribution margin rather than gross revenue;
- attribution method;
- pilot measurement plan.

Otherwise present revenue as an unquantified strategic upside, not ROI.

## Confidence language

- `High`: company/client data and direct measurements.
- `Moderate`: strong public denominator plus defensible benchmark.
- `Low`: scenario dominated by assumptions.
- `Unknown`: insufficient evidence; convert to discovery question.

Display confidence or assumption status next to major model outputs.
