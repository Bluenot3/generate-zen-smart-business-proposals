#!/usr/bin/env python3
"""Validate evidence, savings arithmetic, controls, and proposal deliverables."""

from __future__ import annotations

import argparse
import json
import re
import struct
from datetime import date
from pathlib import Path
from typing import Any

from calculate_savings import ModelError, calculate_model
from validate_research_profile import validate_profile


FACT_KINDS = {"public_fact", "derived_metric", "model_assumption", "client_verified"}
CONFIDENCE = {"high", "moderate", "low", "unknown"}
SYSTEM_STATES = {"confirmed", "strong_signal", "hypothesis", "discovery_question"}
MODES = {
    "executive-plus-evidence",
    "tall-single-sheet",
    "interactive-web",
    "deck",
    "custom",
}
ASSURANCE_TIERS = {"standard", "enterprise", "public-sector"}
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


def _required_bool(
    obj: dict[str, Any], key: str, expected: bool, label: str, errors: list[str]
) -> None:
    if obj.get(key) is not expected:
        errors.append(f"{label}.{key} must be {str(expected).lower()}")


def _close(actual: float, reported: Any, tolerance: float) -> bool:
    try:
        return abs(actual - float(reported)) <= tolerance
    except (TypeError, ValueError):
        return False


def _validate_deliverable_file(
    target: Path, declared_type: str, display_path: str, errors: list[str], warnings: list[str]
) -> None:
    try:
        header = target.read_bytes()[:32]
    except OSError as exc:
        errors.append(f"cannot read deliverable {display_path}: {exc}")
        return

    if declared_type.endswith("_png"):
        if header[:8] != b"\x89PNG\r\n\x1a\n":
            errors.append(f"{display_path} is not a valid PNG")
            return
        width, height = struct.unpack(">II", header[16:24])
        if width < 2000 or height < 2000:
            errors.append(
                f"{display_path} is only {width}×{height}; client-facing proposal PNGs "
                "must be at least 2000 px in both dimensions"
            )
    elif declared_type in {"pdf", "research_appendix"}:
        if not header.startswith(b"%PDF-"):
            errors.append(f"{display_path} is not a valid PDF")
    elif declared_type in {"html", "svg", "source"} and target.stat().st_size == 0:
        errors.append(f"{display_path} is empty")
    elif target.stat().st_size < 1024:
        warnings.append(f"{display_path} is unusually small; inspect the export")


def validate(
    manifest: dict[str, Any], manifest_path: Path, base_dir: Path | None
) -> tuple[list[str], list[str], dict[str, Any] | None]:
    errors: list[str] = []
    warnings: list[str] = []
    audit: dict[str, Any] | None = None

    if PLACEHOLDER.search(json.dumps(manifest, ensure_ascii=False)):
        errors.append("manifest contains placeholder text")

    client = manifest.get("client")
    if not isinstance(client, dict) or not str(client.get("name", "")).strip():
        errors.append("client.name is required")

    proposal = manifest.get("proposal")
    if not isinstance(proposal, dict):
        errors.append("proposal object is required")
        proposal = {}
    if not str(proposal.get("title", "")).strip():
        errors.append("proposal.title is required")
    _parse_date(proposal.get("as_of"), "proposal.as_of", errors)
    if proposal.get("mode") not in MODES:
        errors.append(f"proposal.mode must be one of {sorted(MODES)}")
    if proposal.get("concept_only") is not True:
        warnings.append("proposal.concept_only is not true; verify endorsement language")
    assurance_tier = proposal.get("assurance_tier", "standard")
    if assurance_tier not in ASSURANCE_TIERS:
        errors.append(
            f"proposal.assurance_tier must be one of {sorted(ASSURANCE_TIERS)}"
        )
        assurance_tier = "standard"

    research_profile_path_value = manifest.get("research_profile_path")
    research_profile: dict[str, Any] | None = None
    profile_evidence_ids: set[str] = set()
    if research_profile_path_value:
        if not isinstance(research_profile_path_value, str):
            errors.append("research_profile_path must be a string")
        else:
            research_profile_path = (
                manifest_path.parent / research_profile_path_value
            ).resolve()
            try:
                candidate = json.loads(
                    research_profile_path.read_text(encoding="utf-8")
                )
                if not isinstance(candidate, dict):
                    raise ValueError("research profile root must be an object")
                research_profile = candidate
                profile_errors, profile_warnings, profile_summary = validate_profile(
                    research_profile, research_profile_path
                )
                errors.extend(
                    f"research profile: {message}" for message in profile_errors
                )
                warnings.extend(
                    f"research profile: {message}" for message in profile_warnings
                )
                profile_tier = profile_summary.get("assurance_tier")
                if profile_tier and profile_tier != assurance_tier:
                    errors.append(
                        "research profile assurance_tier does not match proposal"
                    )
                for item in research_profile.get("research", {}).get("evidence", []):
                    if isinstance(item, dict) and str(item.get("id", "")).strip():
                        profile_evidence_ids.add(str(item["id"]).strip())
                manifest_client_name = (
                    str(client.get("name", "")).strip()
                    if isinstance(client, dict)
                    else ""
                )
                profile_client_name = str(profile_summary.get("name", "")).strip()
                if (
                    manifest_client_name
                    and profile_client_name
                    and manifest_client_name.casefold() != profile_client_name.casefold()
                ):
                    warnings.append(
                        "research profile public name differs from manifest client name; "
                        "verify entity scope"
                    )
            except (OSError, json.JSONDecodeError, ValueError) as exc:
                errors.append(f"research profile failed: {exc}")
    elif assurance_tier in {"enterprise", "public-sector"}:
        errors.append(
            f"{assurance_tier} proposals require research_profile_path"
        )

    research = manifest.get("research")
    if not isinstance(research, dict):
        errors.append("research object is required")
        research = {}
    facts = research.get("facts")
    if not isinstance(facts, list):
        errors.append("research.facts must be an array")
        facts = []
    elif not facts and research_profile is None:
        errors.append("research.facts must contain at least one evidence record")
    fact_ids: set[str] = set(profile_evidence_ids)
    for index, fact in enumerate(facts, start=1):
        prefix = f"research.facts[{index}]"
        if not isinstance(fact, dict):
            errors.append(f"{prefix} must be an object")
            continue
        fact_id = str(fact.get("id", "")).strip()
        if not fact_id:
            errors.append(f"{prefix}.id is required")
        elif fact_id in fact_ids:
            errors.append(f"duplicate evidence id: {fact_id}")
        fact_ids.add(fact_id)
        if not str(fact.get("claim", "")).strip():
            errors.append(f"{prefix}.claim is required")
        if fact.get("kind") not in FACT_KINDS:
            errors.append(f"{prefix}.kind must be one of {sorted(FACT_KINDS)}")
        if fact.get("confidence") not in CONFIDENCE:
            errors.append(f"{prefix}.confidence must be one of {sorted(CONFIDENCE)}")
        if fact.get("kind") == "public_fact":
            source_url = str(fact.get("source_url", ""))
            if not source_url.startswith(("https://", "http://")):
                errors.append(f"{prefix}.source_url must be a direct URL")
            if not str(fact.get("source_title", "")).strip():
                errors.append(f"{prefix}.source_title is required")
            _parse_date(fact.get("source_date"), f"{prefix}.source_date", errors)
            _parse_date(fact.get("accessed"), f"{prefix}.accessed", errors)

    systems = research.get("systems", [])
    if not isinstance(systems, list):
        errors.append("research.systems must be an array")
        systems = []
    for index, system in enumerate(systems, start=1):
        prefix = f"research.systems[{index}]"
        if not isinstance(system, dict) or not str(system.get("name", "")).strip():
            errors.append(f"{prefix}.name is required")
            continue
        state = system.get("evidence_state")
        if state not in SYSTEM_STATES:
            errors.append(f"{prefix}.evidence_state must be one of {sorted(SYSTEM_STATES)}")
        if state in {"confirmed", "strong_signal"} and not system.get("evidence_ids"):
            errors.append(f"{prefix} requires evidence_ids for {state}")
        if state in {"hypothesis", "discovery_question"} and not str(
            system.get("discovery_question", "")
        ).strip():
            errors.append(f"{prefix} requires a discovery_question")
        for evidence_id in system.get("evidence_ids", []):
            if evidence_id not in fact_ids:
                errors.append(f"{prefix} references unknown evidence id {evidence_id}")

    model_path_value = manifest.get("savings_model_path")
    if not isinstance(model_path_value, str) or not model_path_value.strip():
        errors.append("savings_model_path is required")
    else:
        model_path = (manifest_path.parent / model_path_value).resolve()
        try:
            model = json.loads(model_path.read_text(encoding="utf-8"))
            audit = calculate_model(model)
            if (
                assurance_tier in {"enterprise", "public-sector"}
                and audit.get("assurance_tier") != assurance_tier
            ):
                errors.append(
                    "savings model assurance_tier does not match proposal"
                )
        except (OSError, json.JSONDecodeError, ModelError) as exc:
            errors.append(f"savings model failed: {exc}")

    reported = manifest.get("reported_metrics")
    if not isinstance(reported, dict):
        errors.append("reported_metrics object is required")
        reported = {}
    if audit:
        totals = audit["totals"]
        comparisons = (
            ("recovered_hours", 0.1),
            ("capacity_value_low", 1.0),
            ("capacity_value_high", 1.0),
        )
        for key, tolerance in comparisons:
            if not _close(float(totals[key]), reported.get(key), tolerance):
                errors.append(
                    f"reported_metrics.{key} does not match audited value {totals[key]}"
                )
        for row in audit["workflows"]:
            for evidence_id in row.get("evidence_ids", []):
                if evidence_id not in fact_ids:
                    errors.append(
                        f"workflow {row['id']} references unknown evidence id {evidence_id}"
                    )

    visual = manifest.get("visual")
    if not isinstance(visual, dict):
        errors.append("visual object is required")
        visual = {}
    _required_bool(visual, "deterministic_typography", True, "visual", errors)
    _required_bool(visual, "generated_art_contains_final_text", False, "visual", errors)
    if proposal.get("mode") == "executive-plus-evidence":
        _required_bool(visual, "has_evidence_sheet", True, "visual", errors)
    if assurance_tier in {"enterprise", "public-sector"}:
        _required_bool(visual, "normal_view_readable", True, "visual", errors)
        _required_bool(visual, "has_research_appendix", True, "visual", errors)

    controls = manifest.get("controls")
    if not isinstance(controls, dict):
        errors.append("controls object is required")
        controls = {}
    _required_bool(
        controls, "integration_verified_or_labeled", True, "controls", errors
    )
    if audit and any(row.get("high_impact") for row in audit["workflows"]):
        _required_bool(controls, "human_decision_boundary", True, "controls", errors)
        _required_bool(controls, "sensitive_data_minimized", True, "controls", errors)
    if assurance_tier in {"enterprise", "public-sector"}:
        for key in (
            "data_classification_defined",
            "least_privilege",
            "audit_logging",
            "retention_defined",
        ):
            _required_bool(controls, key, True, "controls", errors)
        _required_bool(
            controls,
            "compliance_certification_claimed",
            False,
            "controls",
            errors,
        )

    deliverables = manifest.get("deliverables")
    if not isinstance(deliverables, list) or not deliverables:
        errors.append("deliverables must be a non-empty array")
        deliverables = []
    if base_dir:
        for index, item in enumerate(deliverables, start=1):
            if not isinstance(item, dict) or not str(item.get("path", "")).strip():
                errors.append(f"deliverables[{index}].path is required")
                continue
            target = (base_dir / item["path"]).resolve()
            if not target.is_file():
                errors.append(f"missing deliverable: {item['path']}")
            else:
                _validate_deliverable_file(
                    target,
                    str(item.get("type", "")),
                    item["path"],
                    errors,
                    warnings,
                )

    return errors, warnings, audit


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--base-dir", type=Path)
    args = parser.parse_args()

    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    if not isinstance(manifest, dict):
        parser.error("manifest root must be an object")

    errors, warnings, audit = validate(
        manifest, args.manifest.resolve(), args.base_dir.resolve() if args.base_dir else None
    )
    for warning in warnings:
        print(f"WARNING: {warning}")
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    totals = audit["totals"] if audit else {}
    print(
        "VALID: "
        f"{manifest['client']['name']} • "
        f"{totals.get('recovered_hours', 0):,.1f} recovered hours • "
        f"{totals.get('capacity_value_low', 0):,.0f}–"
        f"{totals.get('capacity_value_high', 0):,.0f} "
        f"{audit.get('currency', '') if audit else ''}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
