# Handling: Unclassified — public. Licence: Apache-2.0. Synthetic data only.
import json, hashlib, sys
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

def require(condition, message):
    if not condition:
        raise ValueError(message)

def assessment_outcome(record):
    scores = [r["consensus_score"] for r in record["ratings"]]
    if record["critical_failure"] or any(s is not None and s < 2 for s in scores):
        return "remediation_required"
    if not record["evidence_complete"] or not record["reconciled"] or any(s is None for s in scores):
        return "incomplete"
    return "demonstrated_in_simulation"

def manifest_hash(artifact_ids, artifacts):
    rows = sorted((a,artifacts[a]["sha256"]) for a in artifact_ids)
    return hashlib.sha256(json.dumps(rows,separators=(",",":")).encode()).hexdigest()

def workforce_report(data):
    people = {p["learner_id"] for p in data["learners"] if p["origin"] == "actual"}
    assessed = {a["learner_id"] for a in data["assessments"] if a["learner_id"] in people and a["outcome"] == "demonstrated_in_simulation"}
    credentialed = {c["learner_id"] for c in data["credential_decisions"] if c["learner_id"] in people and c["origin"] == "actual" and c["kind"] == "independent_credential" and c["decision"] == "issued"}
    authorized = {a["learner_id"] for a in data["authorizations"] if a["learner_id"] in people and a["origin"] == "actual" and a["status"] == "granted"}
    placed = {p["learner_id"] for p in data["placements"] if p["learner_id"] in people and p["origin"] == "actual" and p["status"] in ["started","retained"]}
    return {"unique_actual_participants":len(people),"demonstrated_learners":len(assessed),"independently_credentialed_learners":len(credentialed),"placed_learners":len(placed),"employer_authorized_learners":len(authorized)}

def forecast(inputs):
    chain = ["enrolments","completion_rate","competence_rate_given_completion","independent_credential_rate_given_competence","placement_rate_given_credential","retention_rate_given_placement","fte_factor"]
    result = {}; value = None
    for i,key in enumerate(chain):
        if i == 0:
            value = inputs[key]
        else:
            value = None if value is None or inputs[key] is None else value * inputs[key]
        result[key] = value
    return result

def validate(data, schema):
    Draft202012Validator(schema,format_checker=FormatChecker()).validate(data)
    names = {"sources":"source_id","organizations":"organization_id","models":"model_id","competencies":"competency_id","pilots":"pilot_id","scenarios":"scenario_id","fixtures":"fixture_id","requirements":"requirement_id","learners":"learner_id","assessors":"assessor_id","artifacts":"artifact_id","assessments":"assessment_id","mappings":"mapping_id","packets":"packet_id","credential_decisions":"decision_id","authorizations":"authorization_id","placements":"placement_id","audit_events":"event_id"}
    ix = {}
    for table,key in names.items():
        require(len({r[key] for r in data[table]}) == len(data[table]),"Duplicate IDs: " + table)
        ix[table] = {r[key]:r for r in data[table]}
    for table in ["models","competencies","requirements","organizations"]:
        for r in data[table]:
            refs = r.get("source_ids",[r["source_id"]] if "source_id" in r else [])
            require(set(refs) <= set(ix["sources"]),"Unknown source")
    for r in data["roles"]:
        require(r["organization_id"] in ix["organizations"],"Unknown role organization")
    for r in data["models"]:
        require(r["provider_id"] in ix["organizations"],"Unknown provider")
    for c in data["competencies"]:
        require(c["model_id"] in ix["models"],"Unknown competency model")
    for s in data["scenarios"]:
        require(s["model_id"] in ix["models"],"Unknown scenario model")
        require(set(s["competency_ids"]) <= set(ix["competencies"]),"Unknown scenario competency")
        require(set(s["fixture_ids"]) <= set(ix["fixtures"]),"Unknown scenario fixture")
        require(all(ix["competencies"][c]["model_id"] == s["model_id"] for c in s["competency_ids"]),"Cross-model scenario competency")
    for p in data["learners"]:
        require(p["provider_id"] in ix["organizations"],"Unknown learner provider")
    for a in data["artifacts"]:
        require(a["learner_id"] in ix["learners"],"Unknown artifact learner")
        require(a["origin"] == ix["learners"][a["learner_id"]]["origin"],"Artifact/learner origin mismatch")
        require(a["scenario_id"] in ix["scenarios"],"Unknown artifact scenario")
        require(hashlib.sha256(a["content"].encode()).hexdigest() == a["sha256"],"Artifact hash mismatch")
        if a["supersedes"]:
            require(a["supersedes"] in ix["artifacts"] and a["supersedes"] != a["artifact_id"],"Invalid artifact correction link")
    for a in data["assessments"]:
        require(a["learner_id"] in ix["learners"] and a["model_id"] in ix["models"],"Unknown assessment scope")
        expected = {c["competency_id"] for c in data["competencies"] if c["model_id"] == a["model_id"]}
        got = [r["competency_id"] for r in a["ratings"]]
        require(len(got) == len(set(got)) and set(got) == expected,"Assessment competency coverage")
        expected_s = {s["scenario_id"] for s in data["scenarios"] if s["model_id"] == a["model_id"]}
        require(set(a["scenario_ids"]) <= expected_s,"Wrong assessment scenarios")
        if a["evidence_complete"]:
            require(set(a["scenario_ids"]) == expected_s,"Missing scenario coverage")
        require(set(a["assessor_ids"]) <= set(ix["assessors"]),"Unknown assessor")
        assessors = [ix["assessors"][i] for i in a["assessor_ids"]]
        require(all(s["approved"] and s["conflict_resolved"] for s in assessors),"Unapproved/conflicted assessor")
        require(any(not s["instruction_related"] for s in assessors),"No independent assessor")
        for r in a["ratings"]:
            require(set(r["evidence_ids"]) <= set(ix["artifacts"]),"Unknown rating evidence")
            require(all(ix["artifacts"][e]["learner_id"] == a["learner_id"] for e in r["evidence_ids"]),"Wrong learner evidence")
            if a["evidence_complete"]:
                require(r["evidence_ids"] and r["assessor_a_score"] is not None and r["assessor_b_score"] is not None,"Incomplete independent observation")
        if a["evidence_complete"]:
            evidence = [ix["artifacts"][e] for r in a["ratings"] for e in r["evidence_ids"]]
            for sid in a["scenario_ids"]:
                require(set(ix["scenarios"][sid]["required_artifact_types"]) <= {e["type"] for e in evidence if e["scenario_id"] == sid},"Missing scenario artifact type")
        require(a["outcome"] == assessment_outcome(a),"Invalid assessment outcome")
        if a["previous_attempt_id"]:
            require(a["previous_attempt_id"] in ix["assessments"] and a["previous_attempt_id"] != a["assessment_id"],"Missing previous attempt")
            require(ix["assessments"][a["previous_attempt_id"]]["learner_id"] == a["learner_id"],"Wrong reassessment learner")
    for m in data["mappings"]:
        require(m["requirement_id"] in ix["requirements"] and set(m["artifact_ids"]) <= set(ix["artifacts"]),"Orphan mapping")
        if m["status"] == "accepted":
            require(m["reviewer_ref"] and m["artifact_ids"],"Accepted mapping lacks review/evidence")
    for p in data["packets"]:
        require(p["learner_id"] in ix["learners"] and p["assessment_id"] in ix["assessments"],"Unknown packet scope")
        require(ix["assessments"][p["assessment_id"]]["learner_id"] == p["learner_id"],"Wrong packet learner")
        require(set(p["requirement_ids"]) <= set(ix["requirements"]) and set(p["mapping_ids"]) <= set(ix["mappings"]) and set(p["artifact_ids"]) <= set(ix["artifacts"]),"Unknown packet reference")
        require(all(ix["artifacts"][e]["program_id"] == p["program_id"] and ix["artifacts"][e]["learner_id"] == p["learner_id"] for e in p["artifact_ids"]),"Wrong program/learner evidence")
        if p["purpose"] == "actual_submission":
            require(all(ix["artifacts"][e]["origin"] == "actual" for e in p["artifact_ids"]),"Synthetic actual submission")
        if p["status"] != "draft":
            require(p["edition"] and p["signatory_ref"],"Missing edition/signatory")
            require(ix["assessments"][p["assessment_id"]]["outcome"] == "demonstrated_in_simulation","Assessment not demonstrated")
            scope = [r for r in data["requirements"] if r["scheme_id"] == p["scheme_id"] and r["edition"] == p["edition"]]
            require(scope and all(r["status"] == "verified" and r["applicability"] != "pending" and r["official_clause"] for r in scope),"Unverified scheme requirements")
            needed = {r["requirement_id"] for r in scope if r["applicability"] == "applicable"}
            require(needed and set(p["requirement_ids"]) == needed,"Incomplete applicable requirement scope")
            for rid in needed:
                accepted = [ix["mappings"][mid] for mid in p["mapping_ids"] if ix["mappings"][mid]["requirement_id"] == rid and ix["mappings"][mid]["status"] == "accepted"]
                require(accepted,"Unreviewed requirement mapping")
                require(all(set(m["artifact_ids"]) <= set(p["artifact_ids"]) for m in accepted),"Manifest missing mapped evidence")
            require(p["manifest_sha256"] == manifest_hash(p["artifact_ids"],ix["artifacts"]),"Manifest changed after freeze")
        if p["status"] in ["submitted","decision_received"]:
            require(p["submission_receipt_ref"],"Missing submission receipt")
        if p["status"] == "decision_received":
            require(p["external_decision_ref"],"Missing external decision")
    for c in data["credential_decisions"]:
        require(c["learner_id"] in ix["learners"] and c["issuer_id"] in ix["organizations"] and c["assessment_id"] in ix["assessments"] and c["packet_id"] in ix["packets"],"Orphan credential decision")
        require(c["origin"] == ix["learners"][c["learner_id"]]["origin"],"Credential origin mismatch")
        require(ix["assessments"][c["assessment_id"]]["learner_id"] == c["learner_id"] and ix["packets"][c["packet_id"]]["learner_id"] == c["learner_id"],"Wrong credential learner")
        if c["decision"] == "issued":
            require(c["evidence_ref"] and c["issuer_verification_status"] == "verified","Unverified issuance")
            if c["kind"] == "independent_credential":
                require(c["issuer_id"] != ix["learners"][c["learner_id"]]["provider_id"],"Provider not independent issuer")
                require(ix["packets"][c["packet_id"]]["status"] == "decision_received","Missing independent decision packet")
    for table,status_key,active in [("authorizations","status",["granted"]),("placements","status",["started","retained"])]:
        for r in data[table]:
            require(r["learner_id"] in ix["learners"] and r["employer_id"] in ix["organizations"],"Unknown employer/learner")
            require(r["origin"] == ix["learners"][r["learner_id"]]["origin"],"Work record origin mismatch")
            if r[status_key] in active:
                require(r["evidence_ref"],"Missing employer evidence")
    for p in data["portability"]:
        require(p["recognition_status"] == "unconfirmed","Unsupported portability claim: baseline contains no receiving-body evidence contract")
    return {"validation":"passed","workforce_actuals":workforce_report(data),"forecast":forecast(data["cohort_inputs"])}

if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
    data = json.loads((root/"workforce_efile.dataset.json").read_text(encoding="utf-8"))
    schema = json.loads((root/"workforce_efile.schema.json").read_text(encoding="utf-8"))
    print(json.dumps(validate(data,schema),indent=2))
