# Proposal Manifest and Savings Schema

Use JSON so facts, assumptions, audited calculations and deliverables can be validated independently of the visual.

## Contents

1. Research profile
2. Savings model
3. Proposal manifest
4. Validation behavior

## Research profile

Use `assets/templates/research-profile.enterprise.example.json` as the structural template. The profile is the upstream source of truth for:

- entity and scope resolution;
- coverage status across all organization-intelligence domains;
- evidence records;
- systems and integration signals;
- digital-channel observations;
- financial/operating availability;
- procurement and contractor readiness;
- at least 12 candidate opportunities;
- selected opportunity IDs and discovery questions.

Validate and rank it:

```bash
python3 scripts/validate_research_profile.py research-profile.json
python3 scripts/score_opportunities.py research-profile.json --out opportunity-ranking.json
```

Existing proposal manifests without a research profile continue to validate as `standard`. Enterprise and public-sector manifests require the profile.

## Savings model

```json
{
  "client": "Example Organization",
  "as_of": "2026-07-28",
  "currency": "USD",
  "assurance_tier": "enterprise",
  "affected_roles": 24,
  "operating_weeks": 52,
  "loaded_hourly_rate": {"low": 30, "high": 45, "kind": "model_assumption"},
  "workflows": [
    {
      "id": "background-screening",
      "name": "Background screening",
      "annual_volume": 500,
      "manual_minutes": 150,
      "managed_minutes": 25,
      "manual_handoffs": 12,
      "managed_handoffs": 3,
      "input_kind": "model_assumption",
      "confidence": "low",
      "financial_class": "recovered_capacity",
      "evidence_ids": ["fact-001"],
      "human_owner": "HR",
      "high_impact": true,
      "volume_basis": "Public denominator or explicit scenario.",
      "manual_time_basis": "Observed, client-reported or named benchmark.",
      "managed_time_basis": "Includes human review, exceptions and quality checks.",
      "exception_rate": 0.15
    }
  ]
}
```

## Proposal manifest

```json
{
  "schema_version": "2.0",
  "client": {
    "name": "Example Organization",
    "scope": "Illustrative six-branch association"
  },
  "proposal": {
    "title": "Example Automation Kit",
    "as_of": "2026-07-28",
    "mode": "executive-plus-evidence",
    "assurance_tier": "enterprise",
    "concept_only": true
  },
  "research_profile_path": "research-profile.json",
  "research": {
    "facts": [
      {
        "id": "fact-001",
        "claim": "Exact supported claim",
        "kind": "public_fact",
        "source_title": "Official source",
        "source_url": "https://example.org/source",
        "source_date": "2026-01-01",
        "accessed": "2026-07-28",
        "confidence": "high"
      }
    ],
    "systems": [
      {
        "name": "Microsoft 365",
        "evidence_state": "hypothesis",
        "evidence_ids": [],
        "discovery_question": "Confirm tenant, licenses and DLP policies."
      }
    ]
  },
  "savings_model_path": "savings-model.json",
  "reported_metrics": {
    "recovered_hours": 1041.7,
    "capacity_value_low": 31250,
    "capacity_value_high": 46875
  },
  "visual": {
    "deterministic_typography": true,
    "generated_art_contains_final_text": false,
    "has_evidence_sheet": true,
    "official_logo": true,
    "normal_view_readable": true,
    "has_research_appendix": true
  },
  "controls": {
    "human_decision_boundary": true,
    "sensitive_data_minimized": true,
    "integration_verified_or_labeled": true,
    "data_classification_defined": true,
    "least_privilege": true,
    "audit_logging": true,
    "retention_defined": true,
    "compliance_certification_claimed": false
  },
  "deliverables": [
    {"type": "executive_png", "path": "output/executive.png"},
    {"type": "evidence_png", "path": "output/evidence.png"},
    {"type": "pdf", "path": "output/proposal.pdf"}
  ]
}
```

## Validation behavior

`scripts/calculate_savings.py` computes the exact workflow and total model.

`scripts/validate_proposal.py` checks:

- required manifest structure;
- assurance-tier and research-profile requirements;
- evidence completeness;
- systems classification;
- enterprise research-profile validation and evidence linkage;
- model arithmetic versus reported metrics;
- visual/control declarations;
- high-impact human decision boundary;
- deliverable existence when `--base-dir` is supplied;
- placeholder tokens and invalid dates.
