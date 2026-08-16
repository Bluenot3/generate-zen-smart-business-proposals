#!/usr/bin/env python3
"""Rank research-profile opportunities with a deterministic evidence adjustment."""

from __future__ import annotations

import argparse
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any

from validate_research_profile import validate_profile


POSITIVE_WEIGHTS = {
    "frequency": Decimal("0.10"),
    "labor_burden": Decimal("0.12"),
    "handoffs": Decimal("0.06"),
    "data_readiness": Decimal("0.10"),
    "integration_feasibility": Decimal("0.10"),
    "exception_predictability": Decimal("0.06"),
    "strategic_value": Decimal("0.08"),
    "buyer_priority": Decimal("0.08"),
    "procurement_fit": Decimal("0.06"),
    "time_to_value": Decimal("0.06"),
}
INVERSE_WEIGHTS = {
    "control_risk": Decimal("0.08"),
    "implementation_effort": Decimal("0.06"),
    "change_resistance": Decimal("0.04"),
}
CONFIDENCE_MULTIPLIER = {
    "high": Decimal("1.00"),
    "moderate": Decimal("0.90"),
    "low": Decimal("0.75"),
    "unknown": Decimal("0.60"),
}


def _score(scorecard: dict[str, Any]) -> Decimal:
    total = Decimal("0")
    for key, weight in POSITIVE_WEIGHTS.items():
        total += Decimal(str(scorecard[key])) / Decimal("5") * weight
    for key, weight in INVERSE_WEIGHTS.items():
        reversed_score = Decimal("6") - Decimal(str(scorecard[key]))
        total += reversed_score / Decimal("5") * weight
    return total * Decimal("100")


def rank(profile: dict[str, Any], top: int) -> dict[str, Any]:
    errors, warnings, summary = validate_profile(profile)
    if errors:
        raise ValueError("research profile is invalid: " + "; ".join(errors))

    rows: list[dict[str, Any]] = []
    for item in profile["opportunities"]:
        raw = _score(item["scorecard"])
        multiplier = CONFIDENCE_MULTIPLIER[item["confidence"]]
        adjusted = raw * multiplier
        rows.append(
            {
                "id": item["id"],
                "name": item["name"],
                "outcome": item["outcome"],
                "financial_class": item["financial_class"],
                "confidence": item["confidence"],
                "raw_score": float(
                    raw.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
                ),
                "confidence_adjusted_score": float(
                    adjusted.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
                ),
                "human_owner": item["human_owner"],
                "success_metric": item["success_metric"],
            }
        )
    rows.sort(
        key=lambda row: (row["confidence_adjusted_score"], row["raw_score"]),
        reverse=True,
    )
    for index, row in enumerate(rows, start=1):
        row["rank"] = index

    return {
        "organization": summary.get("name"),
        "assurance_tier": summary.get("assurance_tier"),
        "method": {
            "positive_weights": {
                key: float(value) for key, value in POSITIVE_WEIGHTS.items()
            },
            "inverse_weights": {
                key: float(value) for key, value in INVERSE_WEIGHTS.items()
            },
            "confidence_multiplier": {
                key: float(value) for key, value in CONFIDENCE_MULTIPLIER.items()
            },
            "note": (
                "Scores prioritize evidence-adjusted fit; they do not replace "
                "workflow economics, security review or client discovery."
            ),
        },
        "warnings": warnings,
        "ranked_opportunities": rows,
        "recommended_shortlist": [row["id"] for row in rows[:top]],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("profile", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--top", type=int, default=5)
    args = parser.parse_args()
    if args.top < 1:
        parser.error("--top must be at least 1")

    try:
        profile = json.loads(args.profile.read_text(encoding="utf-8"))
        if not isinstance(profile, dict):
            raise ValueError("profile root must be an object")
        result = rank(profile, args.top)
    except (OSError, json.JSONDecodeError, ValueError, KeyError) as exc:
        parser.error(str(exc))

    payload = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.out:
        args.out.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
