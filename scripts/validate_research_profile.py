#!/usr/bin/env python3
"""Validate an auditable organization-intelligence research profile."""

from __future__ import annotations

import argparse
import json
import re
from datetime import date
from pathlib import Path
from typing import Any


ASSURANCE_TIERS = {"standard", "enterprise", "public-sector"}
ORGANIZATION_TYPES = {
    "public_company",
    "private_company",
    "small_business",
    "nonprofit",
    "membership",
    "government",
    "public_authority",
    "education",
    "athletics",
    "healthcare",
    "other",
}
FACT_KINDS = {"public_fact", "derived_metric", "model_assumption", "client_verified"}
CONFIDENCE = {"high", "moderate", "low", "unknown"}
SOURCE_CLASSES = {
    "primary",
    "government",
    "official_vendor",
    "credible_secondary",
    "client_material",
    "none",
}
ENTITY_STATES = {"resolved", "partial", "unresolved"}
COVERAGE_STATES = {
    "verified",
    "partial",
    "not_public",
    "not_applicable",
    "unresolved",
}
COVERAGE_DOMAINS = {
    "identity",
    "operating_footprint",
    "offerings",
    "customer_member_journey",
    "workforce",
    "financials",
    "strategy",
    "technology",
    "digital_channels",
    "forms_portals",
    "procurement_vendor_behavior",
    "compliance_risk",
    "brand_visual",
    "public_reputation",
}
SYSTEM_STATES = {"confirmed", "strong_signal", "hypothesis", "discovery_question"}
CHANNEL_STATES = {"active", "inactive", "not_found", "unverified", "not_applicable"}
FINANCIAL_AVAILABILITY = {
    "public",
    "partial",
    "not_public",
    "not_applicable",
    "unresolved",
}
READINESS = {"high", "moderate", "low", "unknown"}
OUTCOMES = {
    "time_capacity",
    "cash_cost_avoidance",
    "service_revenue",
    "risk_decision_quality",
}
FINANCIAL_CLASSES = {
    "recovered_capacity",
    "cash_savings",
    "cost_avoidance",
    "revenue_opportunity",
    "risk_reduction",
    "unquantified",
}
SCORE_FIELDS = {
    "frequency",
    "labor_burden",
    "handoffs",
    "data_readiness",
    "integration_feasibility",
    "exception_predictability",
    "strategic_value",
    "buyer_priority",
    "procurement_fit",
    "time_to_value",
    "control_risk",
    "implementation_effort",
    "change_resistance",
}
PLACEHOLDER = re.compile(r"\b(TODO|TBD|LOREM IPSUM)\b|\[INSERT[^\]]*\]", re.I)


def _parse_date(value: Any, label: str, errors: list[str]) -> date | None:
    if not isinstance(value, str):
        errors.append(f"{label} must be an ISO date")
        return None
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        errors.append(f"{label} must be YYYY-MM-DD")
        return None
    if parsed > date.today():
        errors.append(f"{label} cannot be in the future")
    return parsed


def _nonempty(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _reference_ids(
    value: Any,
    label: str,
    evidence_ids: set[str],
    errors: list[str],
    required: bool = False,
) -> list[str]:
    if value is None and not required:
        return []
    if not isinstance(value, list):
        errors.append(f"{label} must be an array")
        return []
    if required and not value:
        errors.append(f"{label} must contain at least one evidence id")
    result: list[str] = []
    for item in value:
        evidence_id = str(item).strip()
        if not evidence_id:
            errors.append(f"{label} contains an empty evidence id")
            continue
        if evidence_id not in evidence_ids:
            errors.append(f"{label} references unknown evidence id {evidence_id}")
        result.append(evidence_id)
    return result


def _require_string(
    obj: dict[str, Any], key: str, label: str, errors: list[str]
) -> None:
    if not _nonempty(obj.get(key)):
        errors.append(f"{label}.{key} is required")


def _require_list(
    obj: dict[str, Any], key: str, label: str, errors: list[str]
) -> list[Any]:
    value = obj.get(key)
    if not isinstance(value, list) or not value:
        errors.append(f"{label}.{key} must be a non-empty array")
        return []
    return value


def validate_profile(
    profile: dict[str, Any], profile_path: Path | None = None
) -> tuple[list[str], list[str], dict[str, Any]]:
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(profile, dict):
        return ["profile root must be an object"], [], {}
    if PLACEHOLDER.search(json.dumps(profile, ensure_ascii=False)):
        errors.append("research profile contains placeholder text")

    schema_version = str(profile.get("schema_version", "")).strip()
    if not schema_version.startswith("2."):
        errors.append("schema_version must be a 2.x version")

    assurance_tier = profile.get("assurance_tier")
    if assurance_tier not in ASSURANCE_TIERS:
        errors.append(f"assurance_tier must be one of {sorted(ASSURANCE_TIERS)}")
        assurance_tier = "standard"

    organization = profile.get("organization")
    if not isinstance(organization, dict):
        errors.append("organization object is required")
        organization = {}
    for key in ("public_name", "scope", "official_domain"):
        _require_string(organization, key, "organization", errors)
    if organization.get("organization_type") not in ORGANIZATION_TYPES:
        errors.append(
            f"organization.organization_type must be one of "
            f"{sorted(ORGANIZATION_TYPES)}"
        )
    entity_resolution = organization.get("entity_resolution")
    if not isinstance(entity_resolution, dict):
        errors.append("organization.entity_resolution object is required")
        entity_resolution = {}
    if entity_resolution.get("status") not in ENTITY_STATES:
        errors.append(
            "organization.entity_resolution.status must be resolved, partial or unresolved"
        )

    research = profile.get("research")
    if not isinstance(research, dict):
        errors.append("research object is required")
        research = {}
    _parse_date(research.get("as_of"), "research.as_of", errors)

    evidence = research.get("evidence")
    if not isinstance(evidence, list) or not evidence:
        errors.append("research.evidence must be a non-empty array")
        evidence = []
    evidence_ids: set[str] = set()
    for index, item in enumerate(evidence, start=1):
        label = f"research.evidence[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{label} must be an object")
            continue
        evidence_id = str(item.get("id", "")).strip()
        if not evidence_id:
            errors.append(f"{label}.id is required")
        elif evidence_id in evidence_ids:
            errors.append(f"duplicate evidence id: {evidence_id}")
        else:
            evidence_ids.add(evidence_id)
        _require_string(item, "claim", label, errors)
        if item.get("kind") not in FACT_KINDS:
            errors.append(f"{label}.kind must be one of {sorted(FACT_KINDS)}")
        if item.get("confidence") not in CONFIDENCE:
            errors.append(f"{label}.confidence must be one of {sorted(CONFIDENCE)}")
        if item.get("source_class") not in SOURCE_CLASSES:
            errors.append(
                f"{label}.source_class must be one of {sorted(SOURCE_CLASSES)}"
            )
        if item.get("kind") in {"public_fact", "client_verified"}:
            _require_string(item, "source_title", label, errors)
            source_url = str(item.get("source_url", "")).strip()
            if item.get("kind") == "public_fact" and not source_url.startswith(
                ("https://", "http://")
            ):
                errors.append(f"{label}.source_url must be a direct URL")
            _parse_date(item.get("accessed"), f"{label}.accessed", errors)
            if item.get("source_date") is not None:
                _parse_date(item.get("source_date"), f"{label}.source_date", errors)
            elif item.get("date_status") != "undated":
                errors.append(
                    f"{label} requires source_date or date_status set to undated"
                )

    entity_evidence = _reference_ids(
        entity_resolution.get("evidence_ids"),
        "organization.entity_resolution.evidence_ids",
        evidence_ids,
        errors,
        required=entity_resolution.get("status") == "resolved",
    )
    if entity_resolution.get("status") != "resolved" and not _nonempty(
        entity_resolution.get("notes")
    ):
        errors.append("partial or unresolved entity resolution requires notes")

    coverage = research.get("coverage")
    if not isinstance(coverage, list):
        errors.append("research.coverage must be an array")
        coverage = []
    coverage_seen: set[str] = set()
    for index, item in enumerate(coverage, start=1):
        label = f"research.coverage[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{label} must be an object")
            continue
        domain = item.get("domain")
        if domain not in COVERAGE_DOMAINS:
            errors.append(f"{label}.domain must be one of {sorted(COVERAGE_DOMAINS)}")
            continue
        if domain in coverage_seen:
            errors.append(f"duplicate coverage domain: {domain}")
        coverage_seen.add(domain)
        status = item.get("status")
        if status not in COVERAGE_STATES:
            errors.append(f"{label}.status must be one of {sorted(COVERAGE_STATES)}")
        _reference_ids(
            item.get("evidence_ids"),
            f"{label}.evidence_ids",
            evidence_ids,
            errors,
            required=status in {"verified", "partial"},
        )
        if status in {"not_public", "not_applicable", "unresolved"} and not _nonempty(
            item.get("notes")
        ):
            errors.append(f"{label}.notes is required for status {status}")
    if assurance_tier in {"enterprise", "public-sector"}:
        missing_domains = sorted(COVERAGE_DOMAINS - coverage_seen)
        if missing_domains:
            errors.append(
                "enterprise coverage is missing domains: " + ", ".join(missing_domains)
            )

    systems = research.get("systems")
    if not isinstance(systems, list):
        errors.append("research.systems must be an array")
        systems = []
    for index, item in enumerate(systems, start=1):
        label = f"research.systems[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{label} must be an object")
            continue
        _require_string(item, "name", label, errors)
        _require_string(item, "category", label, errors)
        state = item.get("evidence_state")
        if state not in SYSTEM_STATES:
            errors.append(
                f"{label}.evidence_state must be one of {sorted(SYSTEM_STATES)}"
            )
        _reference_ids(
            item.get("evidence_ids"),
            f"{label}.evidence_ids",
            evidence_ids,
            errors,
            required=state in {"confirmed", "strong_signal"},
        )
        if state in {"hypothesis", "discovery_question"} and not _nonempty(
            item.get("discovery_question")
        ):
            errors.append(f"{label}.discovery_question is required for {state}")
        if item.get("last_signal_date") is not None:
            _parse_date(
                item.get("last_signal_date"), f"{label}.last_signal_date", errors
            )

    channels = research.get("digital_channels")
    if not isinstance(channels, list):
        errors.append("research.digital_channels must be an array")
        channels = []
    channel_types: set[str] = set()
    for index, item in enumerate(channels, start=1):
        label = f"research.digital_channels[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{label} must be an object")
            continue
        _require_string(item, "channel", label, errors)
        channel = str(item.get("channel", "")).strip().lower()
        channel_types.add(channel)
        state = item.get("state")
        if state not in CHANNEL_STATES:
            errors.append(f"{label}.state must be one of {sorted(CHANNEL_STATES)}")
        if state in {"active", "inactive"}:
            url = str(item.get("official_url", "")).strip()
            if not url.startswith(("https://", "http://")):
                errors.append(f"{label}.official_url must be a direct URL")
            _reference_ids(
                item.get("evidence_ids"),
                f"{label}.evidence_ids",
                evidence_ids,
                errors,
                required=True,
            )
            _parse_date(
                item.get("observation_start"), f"{label}.observation_start", errors
            )
            _parse_date(item.get("observation_end"), f"{label}.observation_end", errors)
        score = item.get("professionalism_score")
        if score is not None:
            try:
                numeric_score = float(score)
            except (TypeError, ValueError):
                errors.append(f"{label}.professionalism_score must be numeric")
            else:
                if numeric_score < 0 or numeric_score > 5:
                    errors.append(
                        f"{label}.professionalism_score must be between 0 and 5"
                    )
    if assurance_tier in {"enterprise", "public-sector"}:
        if not channels:
            errors.append("enterprise research requires a digital-channel inventory")
        elif "website" not in channel_types:
            errors.append("digital-channel inventory must include the official website")

    financial = research.get("financial_operating_profile")
    if not isinstance(financial, dict):
        errors.append("research.financial_operating_profile object is required")
        financial = {}
    availability = financial.get("availability")
    if availability not in FINANCIAL_AVAILABILITY:
        errors.append(
            "research.financial_operating_profile.availability must be one of "
            f"{sorted(FINANCIAL_AVAILABILITY)}"
        )
    metrics = financial.get("metrics", [])
    if availability in {"public", "partial"}:
        if not isinstance(metrics, list) or not metrics:
            errors.append("public or partial financial profile requires metrics")
        else:
            for index, metric in enumerate(metrics, start=1):
                label = f"research.financial_operating_profile.metrics[{index}]"
                if not isinstance(metric, dict):
                    errors.append(f"{label} must be an object")
                    continue
                for key in ("name", "value", "unit", "period", "kind"):
                    if key not in metric or metric.get(key) in (None, ""):
                        errors.append(f"{label}.{key} is required")
                if metric.get("kind") not in FACT_KINDS:
                    errors.append(
                        f"{label}.kind must be one of {sorted(FACT_KINDS)}"
                    )
                _reference_ids(
                    metric.get("evidence_ids"),
                    f"{label}.evidence_ids",
                    evidence_ids,
                    errors,
                    required=True,
                )
    elif availability in {"not_public", "not_applicable", "unresolved"} and not _nonempty(
        financial.get("notes")
    ):
        errors.append(
            "non-public, not-applicable or unresolved financial profile requires notes"
        )

    procurement = research.get("procurement_profile")
    if not isinstance(procurement, dict):
        errors.append("research.procurement_profile object is required")
        procurement = {}
    readiness = procurement.get("readiness")
    if readiness not in READINESS:
        errors.append(
            f"research.procurement_profile.readiness must be one of {sorted(READINESS)}"
        )
    _reference_ids(
        procurement.get("evidence_ids"),
        "research.procurement_profile.evidence_ids",
        evidence_ids,
        errors,
        required=readiness in {"high", "moderate", "low"},
    )
    for key in ("likely_buyers", "buying_route", "signals", "barriers"):
        if not isinstance(procurement.get(key), list):
            errors.append(f"research.procurement_profile.{key} must be an array")
    if readiness == "unknown" and not _nonempty(procurement.get("notes")):
        errors.append("unknown procurement readiness requires notes")
    if assurance_tier == "public-sector":
        if procurement.get("public_procurement_checked") is not True:
            errors.append(
                "public-sector profiles must set public_procurement_checked to true"
            )
        if not isinstance(procurement.get("records_checked"), list) or not procurement.get(
            "records_checked"
        ):
            errors.append("public-sector profiles require records_checked")

    opportunities = profile.get("opportunities")
    if not isinstance(opportunities, list):
        errors.append("opportunities must be an array")
        opportunities = []
    minimum = 12 if assurance_tier in {"enterprise", "public-sector"} else 3
    if len(opportunities) < minimum:
        errors.append(
            f"{assurance_tier} profiles require at least {minimum} opportunity candidates"
        )
    opportunity_ids: set[str] = set()
    for index, item in enumerate(opportunities, start=1):
        label = f"opportunities[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{label} must be an object")
            continue
        opportunity_id = str(item.get("id", "")).strip()
        if not opportunity_id:
            errors.append(f"{label}.id is required")
        elif opportunity_id in opportunity_ids:
            errors.append(f"duplicate opportunity id: {opportunity_id}")
        else:
            opportunity_ids.add(opportunity_id)
        for key in (
            "name",
            "pain_hypothesis",
            "trigger",
            "current_state",
            "target_state",
            "human_owner",
            "success_metric",
        ):
            _require_string(item, key, label, errors)
        if item.get("outcome") not in OUTCOMES:
            errors.append(f"{label}.outcome must be one of {sorted(OUTCOMES)}")
        if item.get("financial_class") not in FINANCIAL_CLASSES:
            errors.append(
                f"{label}.financial_class must be one of "
                f"{sorted(FINANCIAL_CLASSES)}"
            )
        if item.get("confidence") not in CONFIDENCE:
            errors.append(f"{label}.confidence must be one of {sorted(CONFIDENCE)}")
        _reference_ids(
            item.get("evidence_ids"),
            f"{label}.evidence_ids",
            evidence_ids,
            errors,
            required=True,
        )
        for key in ("integration_options", "discovery_questions"):
            _require_list(item, key, label, errors)
        scorecard = item.get("scorecard")
        if not isinstance(scorecard, dict):
            errors.append(f"{label}.scorecard object is required")
        else:
            missing_scores = sorted(SCORE_FIELDS - set(scorecard))
            if missing_scores:
                errors.append(
                    f"{label}.scorecard is missing: " + ", ".join(missing_scores)
                )
            for key in SCORE_FIELDS & set(scorecard):
                try:
                    score = float(scorecard[key])
                except (TypeError, ValueError):
                    errors.append(f"{label}.scorecard.{key} must be numeric")
                    continue
                if score < 1 or score > 5:
                    errors.append(f"{label}.scorecard.{key} must be between 1 and 5")

    selected = profile.get("selected_opportunity_ids")
    if not isinstance(selected, list):
        errors.append("selected_opportunity_ids must be an array")
        selected = []
    if assurance_tier in {"enterprise", "public-sector"} and not 3 <= len(selected) <= 5:
        errors.append("enterprise selected_opportunity_ids must contain 3 to 5 ids")
    for opportunity_id in selected:
        if opportunity_id not in opportunity_ids:
            errors.append(
                f"selected_opportunity_ids references unknown id {opportunity_id}"
            )

    discovery_questions = profile.get("discovery_questions")
    if not isinstance(discovery_questions, list) or len(discovery_questions) < 3:
        errors.append("discovery_questions must contain at least three questions")

    if assurance_tier in {"enterprise", "public-sector"}:
        unresolved_count = sum(
            1
            for item in coverage
            if isinstance(item, dict) and item.get("status") == "unresolved"
        )
        if unresolved_count > 4:
            warnings.append(
                f"{unresolved_count} coverage domains remain unresolved; "
                "keep claims conservative"
            )
        if entity_resolution.get("status") != "resolved":
            warnings.append("entity scope is not fully resolved; do not issue a firm quote")

    summary = {
        "name": organization.get("public_name"),
        "assurance_tier": assurance_tier,
        "evidence_count": len(evidence_ids),
        "coverage_count": len(coverage_seen),
        "systems_count": len(systems),
        "channels_count": len(channels),
        "opportunity_count": len(opportunities),
        "selected_count": len(selected),
        "entity_evidence_count": len(entity_evidence),
        "path": str(profile_path) if profile_path else None,
    }
    return errors, warnings, summary


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("profile", type=Path)
    args = parser.parse_args()

    try:
        payload = json.loads(args.profile.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    if not isinstance(payload, dict):
        parser.error("profile root must be an object")

    errors, warnings, summary = validate_profile(payload, args.profile.resolve())
    for warning in warnings:
        print(f"WARNING: {warning}")
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print(
        "VALID: "
        f"{summary.get('name', '')} • "
        f"{summary.get('assurance_tier', '')} assurance • "
        f"{summary.get('evidence_count', 0)} evidence records • "
        f"{summary.get('opportunity_count', 0)} opportunities"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
