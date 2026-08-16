#!/usr/bin/env python3
"""Validate and calculate an auditable workflow-capacity model."""

from __future__ import annotations

import argparse
import json
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any


class ModelError(ValueError):
    pass


ASSURANCE_TIERS = {"standard", "enterprise", "public-sector"}
INPUT_KINDS = {"public_fact", "derived_metric", "model_assumption", "client_verified"}
CONFIDENCE = {"high", "moderate", "low", "unknown"}
FINANCIAL_CLASSES = {
    "recovered_capacity",
    "cash_savings",
    "cost_avoidance",
    "revenue_opportunity",
    "risk_reduction",
    "unquantified",
}


def _decimal(value: Any, label: str) -> Decimal:
    try:
        result = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ModelError(f"{label} must be numeric") from exc
    if not result.is_finite():
        raise ModelError(f"{label} must be finite")
    return result


def _nonnegative(value: Any, label: str) -> Decimal:
    result = _decimal(value, label)
    if result < 0:
        raise ModelError(f"{label} cannot be negative")
    return result


def _q1(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def _money(value: Decimal) -> Decimal:
    return value.quantize(Decimal("1"), rounding=ROUND_HALF_UP)


def _json_number(value: Decimal) -> int | float:
    if value == value.to_integral():
        return int(value)
    return float(value)


def calculate_model(model: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(model, dict):
        raise ModelError("model root must be an object")

    client = str(model.get("client", "")).strip()
    if not client:
        raise ModelError("client is required")
    assurance_tier = model.get("assurance_tier", "standard")
    if assurance_tier not in ASSURANCE_TIERS:
        raise ModelError(
            f"assurance_tier must be one of {sorted(ASSURANCE_TIERS)}"
        )

    rate = model.get("loaded_hourly_rate")
    if not isinstance(rate, dict):
        raise ModelError("loaded_hourly_rate must be an object")
    rate_low = _nonnegative(rate.get("low"), "loaded_hourly_rate.low")
    rate_high = _nonnegative(rate.get("high"), "loaded_hourly_rate.high")
    if rate_high < rate_low:
        raise ModelError("loaded_hourly_rate.high cannot be below low")

    workflows = model.get("workflows")
    if not isinstance(workflows, list) or not workflows:
        raise ModelError("workflows must be a non-empty array")

    seen_ids: set[str] = set()
    rows: list[dict[str, Any]] = []
    totals = {
        "manual_hours": Decimal("0"),
        "managed_hours": Decimal("0"),
        "recovered_hours": Decimal("0"),
        "capacity_value_low": Decimal("0"),
        "capacity_value_high": Decimal("0"),
        "handoffs_removed": Decimal("0"),
    }
    sensitivity_totals = {
        "low_recovered_hours": Decimal("0"),
        "high_recovered_hours": Decimal("0"),
        "low_capacity_value": Decimal("0"),
        "high_capacity_value": Decimal("0"),
    }
    has_sensitivity = False

    for index, workflow in enumerate(workflows, start=1):
        if not isinstance(workflow, dict):
            raise ModelError(f"workflow {index} must be an object")
        workflow_id = str(workflow.get("id", "")).strip()
        name = str(workflow.get("name", "")).strip()
        if not workflow_id or not name:
            raise ModelError(f"workflow {index} requires id and name")
        if workflow_id in seen_ids:
            raise ModelError(f"duplicate workflow id: {workflow_id}")
        seen_ids.add(workflow_id)

        volume = _nonnegative(workflow.get("annual_volume"), f"{workflow_id}.annual_volume")
        manual_minutes = _nonnegative(
            workflow.get("manual_minutes"), f"{workflow_id}.manual_minutes"
        )
        managed_minutes = _nonnegative(
            workflow.get("managed_minutes"), f"{workflow_id}.managed_minutes"
        )
        if managed_minutes > manual_minutes:
            raise ModelError(
                f"{workflow_id}.managed_minutes cannot exceed manual_minutes"
            )

        input_kind = workflow.get("input_kind", "model_assumption")
        confidence = workflow.get("confidence", "unknown")
        financial_class = workflow.get("financial_class", "recovered_capacity")
        if input_kind not in INPUT_KINDS:
            raise ModelError(
                f"{workflow_id}.input_kind must be one of {sorted(INPUT_KINDS)}"
            )
        if confidence not in CONFIDENCE:
            raise ModelError(
                f"{workflow_id}.confidence must be one of {sorted(CONFIDENCE)}"
            )
        if financial_class not in FINANCIAL_CLASSES:
            raise ModelError(
                f"{workflow_id}.financial_class must be one of "
                f"{sorted(FINANCIAL_CLASSES)}"
            )
        evidence_ids = workflow.get("evidence_ids", [])
        if not isinstance(evidence_ids, list):
            raise ModelError(f"{workflow_id}.evidence_ids must be an array")
        human_owner = workflow.get("human_owner")
        if assurance_tier in {"enterprise", "public-sector"}:
            if not evidence_ids:
                raise ModelError(
                    f"{workflow_id}.evidence_ids is required for {assurance_tier}"
                )
            if not str(human_owner or "").strip():
                raise ModelError(
                    f"{workflow_id}.human_owner is required for {assurance_tier}"
                )
            for key in ("volume_basis", "manual_time_basis", "managed_time_basis"):
                if not str(workflow.get(key, "")).strip():
                    raise ModelError(
                        f"{workflow_id}.{key} is required for {assurance_tier}"
                    )
        if "exception_rate" in workflow:
            exception_rate = _nonnegative(
                workflow.get("exception_rate"), f"{workflow_id}.exception_rate"
            )
            if exception_rate > 1:
                raise ModelError(f"{workflow_id}.exception_rate cannot exceed 1")

        manual_hours = volume * manual_minutes / Decimal("60")
        managed_hours = volume * managed_minutes / Decimal("60")
        recovered_hours = manual_hours - managed_hours
        value_low = recovered_hours * rate_low
        value_high = recovered_hours * rate_high

        handoffs_removed = Decimal("0")
        if "manual_handoffs" in workflow or "managed_handoffs" in workflow:
            before = _nonnegative(
                workflow.get("manual_handoffs", 0), f"{workflow_id}.manual_handoffs"
            )
            after = _nonnegative(
                workflow.get("managed_handoffs", 0), f"{workflow_id}.managed_handoffs"
            )
            if after > before:
                raise ModelError(
                    f"{workflow_id}.managed_handoffs cannot exceed manual_handoffs"
                )
            handoffs_removed = volume * (before - after)

        low_volume = volume
        low_manual = manual_minutes
        low_managed = managed_minutes
        high_volume = volume
        high_manual = manual_minutes
        high_managed = managed_minutes
        sensitivity = workflow.get("sensitivity")
        row_sensitivity: dict[str, Any] | None = None
        if sensitivity is not None:
            has_sensitivity = True
            if not isinstance(sensitivity, dict):
                raise ModelError(f"{workflow_id}.sensitivity must be an object")
            low = sensitivity.get("low")
            high = sensitivity.get("high")
            if not isinstance(low, dict) or not isinstance(high, dict):
                raise ModelError(
                    f"{workflow_id}.sensitivity requires low and high objects"
                )
            low_volume = _nonnegative(
                low.get("annual_volume", volume),
                f"{workflow_id}.sensitivity.low.annual_volume",
            )
            low_manual = _nonnegative(
                low.get("manual_minutes", manual_minutes),
                f"{workflow_id}.sensitivity.low.manual_minutes",
            )
            low_managed = _nonnegative(
                low.get("managed_minutes", managed_minutes),
                f"{workflow_id}.sensitivity.low.managed_minutes",
            )
            high_volume = _nonnegative(
                high.get("annual_volume", volume),
                f"{workflow_id}.sensitivity.high.annual_volume",
            )
            high_manual = _nonnegative(
                high.get("manual_minutes", manual_minutes),
                f"{workflow_id}.sensitivity.high.manual_minutes",
            )
            high_managed = _nonnegative(
                high.get("managed_minutes", managed_minutes),
                f"{workflow_id}.sensitivity.high.managed_minutes",
            )
            if low_managed > low_manual:
                raise ModelError(
                    f"{workflow_id}.sensitivity.low managed minutes exceed manual minutes"
                )
            if high_managed > high_manual:
                raise ModelError(
                    f"{workflow_id}.sensitivity.high managed minutes exceed manual minutes"
                )

        low_recovered = low_volume * (low_manual - low_managed) / Decimal("60")
        high_recovered = high_volume * (high_manual - high_managed) / Decimal("60")
        if low_recovered > high_recovered:
            raise ModelError(
                f"{workflow_id}.sensitivity low recovered hours exceed high"
            )
        low_sensitivity_value = low_recovered * rate_low
        high_sensitivity_value = high_recovered * rate_high
        sensitivity_totals["low_recovered_hours"] += low_recovered
        sensitivity_totals["high_recovered_hours"] += high_recovered
        sensitivity_totals["low_capacity_value"] += low_sensitivity_value
        sensitivity_totals["high_capacity_value"] += high_sensitivity_value
        if sensitivity is not None:
            row_sensitivity = {
                "low": {
                    "annual_volume": _json_number(low_volume),
                    "manual_minutes": _json_number(low_manual),
                    "managed_minutes": _json_number(low_managed),
                    "recovered_hours": _json_number(_q1(low_recovered)),
                    "capacity_value": _json_number(_money(low_sensitivity_value)),
                },
                "base": {
                    "annual_volume": _json_number(volume),
                    "manual_minutes": _json_number(manual_minutes),
                    "managed_minutes": _json_number(managed_minutes),
                    "recovered_hours": _json_number(_q1(recovered_hours)),
                    "capacity_value_low": _json_number(_money(value_low)),
                    "capacity_value_high": _json_number(_money(value_high)),
                },
                "high": {
                    "annual_volume": _json_number(high_volume),
                    "manual_minutes": _json_number(high_manual),
                    "managed_minutes": _json_number(high_managed),
                    "recovered_hours": _json_number(_q1(high_recovered)),
                    "capacity_value": _json_number(_money(high_sensitivity_value)),
                },
            }

        row = {
                "id": workflow_id,
                "name": name,
                "annual_volume": _json_number(volume),
                "manual_minutes": _json_number(manual_minutes),
                "managed_minutes": _json_number(managed_minutes),
                "manual_hours": _json_number(_q1(manual_hours)),
                "managed_hours": _json_number(_q1(managed_hours)),
                "recovered_hours": _json_number(_q1(recovered_hours)),
                "capacity_value_low": _json_number(_money(value_low)),
                "capacity_value_high": _json_number(_money(value_high)),
                "handoffs_removed": _json_number(handoffs_removed),
                "input_kind": input_kind,
                "confidence": confidence,
                "financial_class": financial_class,
                "evidence_ids": evidence_ids,
                "human_owner": human_owner,
                "high_impact": bool(workflow.get("high_impact", False)),
            }
        for key in (
            "volume_basis",
            "manual_time_basis",
            "managed_time_basis",
            "exception_rate",
        ):
            if key in workflow:
                row[key] = workflow[key]
        if row_sensitivity:
            row["sensitivity"] = row_sensitivity
        rows.append(row)

        totals["manual_hours"] += manual_hours
        totals["managed_hours"] += managed_hours
        totals["recovered_hours"] += recovered_hours
        totals["capacity_value_low"] += value_low
        totals["capacity_value_high"] += value_high
        totals["handoffs_removed"] += handoffs_removed

    result_totals = {
        "manual_hours": _json_number(_q1(totals["manual_hours"])),
        "managed_hours": _json_number(_q1(totals["managed_hours"])),
        "recovered_hours": _json_number(_q1(totals["recovered_hours"])),
        "capacity_value_low": _json_number(_money(totals["capacity_value_low"])),
        "capacity_value_high": _json_number(_money(totals["capacity_value_high"])),
        "handoffs_removed": _json_number(totals["handoffs_removed"]),
    }
    if has_sensitivity:
        result_totals["sensitivity"] = {
            "low": {
                "recovered_hours": _json_number(
                    _q1(sensitivity_totals["low_recovered_hours"])
                ),
                "capacity_value": _json_number(
                    _money(sensitivity_totals["low_capacity_value"])
                ),
            },
            "base": {
                "recovered_hours": result_totals["recovered_hours"],
                "capacity_value_low": result_totals["capacity_value_low"],
                "capacity_value_high": result_totals["capacity_value_high"],
            },
            "high": {
                "recovered_hours": _json_number(
                    _q1(sensitivity_totals["high_recovered_hours"])
                ),
                "capacity_value": _json_number(
                    _money(sensitivity_totals["high_capacity_value"])
                ),
            },
        }

    affected_roles = model.get("affected_roles")
    operating_weeks = model.get("operating_weeks", 52)
    if affected_roles is not None:
        roles = _nonnegative(affected_roles, "affected_roles")
        weeks = _nonnegative(operating_weeks, "operating_weeks")
        if roles == 0 or weeks == 0:
            raise ModelError("affected_roles and operating_weeks must be above zero")
        per_role_week = totals["recovered_hours"] / roles / weeks
        result_totals["hours_per_role_per_week"] = _json_number(
            per_role_week.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        )

    return {
        "client": client,
        "assurance_tier": assurance_tier,
        "as_of": model.get("as_of"),
        "currency": model.get("currency", "USD"),
        "loaded_hourly_rate": {
            "low": _json_number(rate_low),
            "high": _json_number(rate_high),
            "kind": rate.get("kind", "model_assumption"),
        },
        "workflow_count": len(rows),
        "workflows": rows,
        "totals": result_totals,
    }


def markdown_report(audit: dict[str, Any]) -> str:
    lines = [
        f"# Savings Audit — {audit['client']}",
        "",
        "| Workflow | Volume | Before | Managed | Hours back | Capacity value |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    currency = audit.get("currency", "USD")
    for row in audit["workflows"]:
        lines.append(
            "| {name} | {volume:,.0f} | {before:g} min | {after:g} min | "
            "{hours:,.1f} h | {low:,.0f}–{high:,.0f} {currency} |".format(
                name=row["name"],
                volume=row["annual_volume"],
                before=row["manual_minutes"],
                after=row["managed_minutes"],
                hours=row["recovered_hours"],
                low=row["capacity_value_low"],
                high=row["capacity_value_high"],
                currency=currency,
            )
        )
    totals = audit["totals"]
    lines.extend(
        [
            "",
            f"- Manual baseline: **{totals['manual_hours']:,.1f} h**",
            f"- Managed work: **{totals['managed_hours']:,.1f} h**",
            f"- Recovered capacity: **{totals['recovered_hours']:,.1f} h**",
            "- Gross capacity value: "
            f"**{totals['capacity_value_low']:,.0f}–"
            f"{totals['capacity_value_high']:,.0f} {currency}**",
        ]
    )
    if "hours_per_role_per_week" in totals:
        lines.append(
            "- Hours per affected role per week: "
            f"**{totals['hours_per_role_per_week']:.2f} h**"
        )
    if "sensitivity" in totals:
        sensitivity = totals["sensitivity"]
        lines.append(
            "- Sensitivity: "
            f"**{sensitivity['low']['recovered_hours']:,.1f}–"
            f"{sensitivity['high']['recovered_hours']:,.1f} recovered hours**; "
            f"**{sensitivity['low']['capacity_value']:,.0f}–"
            f"{sensitivity['high']['capacity_value']:,.0f} {currency}**"
        )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("model", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--markdown", type=Path)
    args = parser.parse_args()

    try:
        source = json.loads(args.model.read_text(encoding="utf-8"))
        audit = calculate_model(source)
    except (OSError, json.JSONDecodeError, ModelError) as exc:
        parser.error(str(exc))

    payload = json.dumps(audit, indent=2, ensure_ascii=False) + "\n"
    if args.out:
        args.out.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")
    if args.markdown:
        args.markdown.write_text(markdown_report(audit), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
