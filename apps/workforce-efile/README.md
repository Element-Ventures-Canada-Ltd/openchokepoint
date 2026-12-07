Handling: Unclassified — public

# Workforce Simulation Accreditation E-File (schema and synthetic demonstrator)

An open schema for recording, in one traceable file, how a person's workplace competence is assessed in simulation and supervised practice: occupations, competency models, a 0 to 3 scoring rubric with critical-failure rules, scenarios, fixtures, assessments, review packets and credential decisions. Built for space and healthcare workforces. Status (6 Dec 2026): schema, validator and synthetic fixtures Built. No real learners, assessors or employers are in this repository, and no issuer, partner or sponsor has accepted it.

## Run it

```bash
pip install jsonschema
python3 validate_workforce_efile.py      # validates the synthetic dataset against the schema
python3 test_workforce_efile.py          # runs the synthetic end-to-end cases
```

## Files

| File | Content |
|---|---|
| `workforce_efile.schema.json` | The schema |
| `workforce_efile.dataset.json` | Occupation records, competency items, scenarios and synthetic fixtures (tier S). Partner and sponsor names are replaced by generic labels |
| `validate_workforce_efile.py`, `test_workforce_efile.py` | Validator and test harness |
| `workforce_efile_tests.json` | Test cases |

## Rules

Personal information never goes in: use synthetic or fully de-identified records only (see DATA-CONTRIBUTIONS.md). A competency score is an assessment of a task under stated conditions, not a rating of a person, firm or supplier.

Licence: Apache-2.0 for code and schema; data under OGL-Canada-2.0.
