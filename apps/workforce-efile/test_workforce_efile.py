# Handling: Unclassified — public. Licence: Apache-2.0. Synthetic data only.
import json, copy, hashlib, sys
from pathlib import Path
from validate_workforce_efile import validate, assessment_outcome, manifest_hash

NOW="2026-11-22T22:25:00Z"
def make_case(base, mid):
    d=copy.deepcopy(base)
    provider=next(m["provider_id"] for m in d["models"] if m["model_id"]==mid)
    d["learners"]=[{"learner_id":"TEST-LEARNER","provider_id":provider,"cohort_id":"SYNTHETIC-COHORT","origin":"synthetic","consent_or_basis_ref":"TEST-NOT-REAL-CONSENT"}]
    d["assessors"]=[{"assessor_id":"TEST-A","qualification_ref":"TEST-SME-A","approved":True,"instruction_related":True,"conflict_resolved":True},{"assessor_id":"TEST-B","qualification_ref":"TEST-SME-B","approved":True,"instruction_related":False,"conflict_resolved":True}]
    scenario_ids=[s["scenario_id"] for s in d["scenarios"] if s["model_id"]==mid]
    for sid in scenario_ids:
        for kind in ["learner_output","assessment","handoff"]:
            content="SYNTHETIC TEST ONLY | "+sid+" | "+kind+" | fixture asserts expected behaviors, not observed human performance"
            d["artifacts"].append({"artifact_id":sid+"-"+kind,"learner_id":"TEST-LEARNER","program_id":"TEST-PROGRAM","scenario_id":sid,"type":kind,"origin":"synthetic","content":content,"sha256":hashlib.sha256(content.encode()).hexdigest(),"captured_at":NOW,"storage_ref":"synthetic:inline","version":"1","supersedes":None,"collection_basis_ref":"TEST-BASIS","retention_policy_ref":"TEST-RETENTION"})
    validate(d,SCHEMA)
    evidence=[a["artifact_id"] for a in d["artifacts"]]
    ratings=[{"competency_id":c["competency_id"],"assessor_a_score":2,"assessor_b_score":2,"consensus_score":2,"evidence_ids":evidence,"rationale":"Synthetic benchmark: expected behavior independently demonstrated; not a human observation."} for c in d["competencies"] if c["model_id"]==mid]
    a={"assessment_id":"TEST-ATTEMPT-1","learner_id":"TEST-LEARNER","model_id":mid,"scenario_ids":scenario_ids,"assessor_ids":["TEST-A","TEST-B"],"ratings":ratings,"critical_failure":False,"evidence_complete":True,"reconciled":True,"outcome":"demonstrated_in_simulation","previous_attempt_id":None}
    d["assessments"]=[a]
    validate(d,SCHEMA)
    d["requirements"].append({"requirement_id":"TEST-REQ","scheme_id":"SYNTHETIC-SCHEME","edition":"TEST-1","official_clause":"TEST-ONLY-NOT-OFFICIAL","theme":"Synthetic test acceptance requirement","status":"verified","applicability":"applicable","source_id":"D01"})
    d["mappings"]=[{"mapping_id":"TEST-MAP","requirement_id":"TEST-REQ","artifact_ids":evidence,"status":"accepted","reviewer_ref":"TEST-B","rationale":"Synthetic reviewer fixture only."}]
    d["packets"]=[{"packet_id":"TEST-PACKET","learner_id":"TEST-LEARNER","assessment_id":"TEST-ATTEMPT-1","program_id":"TEST-PROGRAM","purpose":"synthetic_test","scheme_id":"SYNTHETIC-SCHEME","edition":"TEST-1","requirement_ids":["TEST-REQ"],"mapping_ids":["TEST-MAP"],"artifact_ids":evidence,"status":"draft","signatory_ref":None,"manifest_sha256":None,"submission_receipt_ref":None,"external_decision_ref":None}]
    for stage in ["capture","assessment","mapping","draft_packet"]:
        d["audit_events"].append({"event_id":"TEST-"+stage,"entity_ref":"TEST-LEARNER","action":stage,"actor_ref":"TEST-HARNESS","at":NOW,"evidence_ref":"synthetic test execution"})
    validate(d,SCHEMA)
    return d

def freeze(d):
    p=d["packets"][0];p.update(status="approved_for_submission",signatory_ref="TEST-SIGNATORY",manifest_sha256=manifest_hash(p["artifact_ids"],{a["artifact_id"]:a for a in d["artifacts"]}))
    validate(d,SCHEMA)
    p.update(status="submitted",submission_receipt_ref="TEST-RECEIPT-NO-REAL-SUBMISSION")
    validate(d,SCHEMA)

def mock_decision(d,kind="independent_credential"):
    p=d["packets"][0];p.update(status="decision_received",external_decision_ref="TEST-DECISION-NO-REAL-CREDENTIAL")
    provider=d["learners"][0]["provider_id"]
    d["credential_decisions"].append({"decision_id":"TEST-DECISION","learner_id":"TEST-LEARNER","assessment_id":p["assessment_id"],"packet_id":p["packet_id"],"kind":kind,"issuer_id":"EXT" if kind=="independent_credential" else provider,"issuer_verification_status":"verified","credential_title":"TEST ONLY - not a recognized credential","scope":"Synthetic test scope","jurisdiction":"TEST ONLY","decision":"issued","evidence_ref":"TEST-DECISION-FIXTURE","origin":"synthetic"})
    validate(d,SCHEMA)

def run(base,schema):
    global SCHEMA
    SCHEMA=schema
    results=[]
    for mid in ["LC02","NA02"]:
        for num in range(1,7):
            d=make_case(base,mid);a=d["assessments"][0];p=d["packets"][0]
            if num==1:
                freeze(d);mock_decision(d);expected="demonstrated_in_simulation"
                detail="Capture -> assessment -> accepted test mapping -> frozen manifest -> mock receipt/independent decision -> zero workforce actuals and authorizations."
            elif num==2:
                for r in a["ratings"]:r.update(assessor_a_score=3,assessor_b_score=3,consensus_score=3)
                a.update(critical_failure=True,outcome="remediation_required");expected="remediation_required";detail="Critical failure overrides strong scores; packet remains draft."
            elif num==3:
                a["ratings"][0].update(assessor_a_score=None,assessor_b_score=None,consensus_score=None,evidence_ids=[])
                a.update(evidence_complete=False,outcome="incomplete");expected="incomplete";detail="Missing observation is incomplete; no fabricated score."
            elif num==4:
                a.update(critical_failure=True,outcome="remediation_required")
                second=copy.deepcopy(a);second.update(assessment_id="TEST-ATTEMPT-2",previous_attempt_id=a["assessment_id"],critical_failure=False,outcome="demonstrated_in_simulation")
                d["assessments"].append(second);p["assessment_id"]=second["assessment_id"]
                freeze(d);mock_decision(d);a=second;expected="demonstrated_in_simulation";detail="Both attempts retained; one learner; no double counting."
            elif num==5:
                d["mappings"][0].update(status="suggested",reviewer_ref=None)
                p.update(status="approved_for_submission",signatory_ref="TEST",edition=None)
                try:validate(d,schema);raise RuntimeError("Unverified packet accepted")
                except ValueError as exc:detail="Approval blocked: "+str(exc)
                p.update(status="draft",edition=None,signatory_ref=None);expected="demonstrated_in_simulation"
            else:
                freeze(d);expected="demonstrated_in_simulation"
                if mid=="NA02":mock_decision(d,"provider_completion")
                detail="No independent issuance; provider completion (NA02) cannot become independent credential; no authorized workforce count."
            report=validate(d,schema)
            assert a["outcome"]==expected
            assert all(v==0 for v in report["workforce_actuals"].values())
            assert not d["authorizations"]
            independent=sum(c["decision"]=="issued" and c["kind"]=="independent_credential" for c in d["credential_decisions"])
            if num==6:assert independent==0
            results.append({"test_id":mid+"-E2E-"+str(num),"kind":"synthetic_end_to_end","expected":expected,"actual":a["outcome"],"passed":True,"detail":detail,"learner_count":len(d["learners"]),"attempt_count":len(d["assessments"]),"synthetic_independent_decisions":independent,"workforce_actuals":report["workforce_actuals"]})
    def reject(name,mutate,frozen=False):
        d=make_case(base,"LC02")
        if frozen:freeze(d)
        mutate(d)
        try:validate(d,schema)
        except Exception as exc:
            results.append({"test_id":name,"kind":"integrity_negative","expected":"rejected","actual":"rejected","passed":True,"detail":str(exc).splitlines()[0]});return
        raise RuntimeError("Invalid case accepted: "+name)
    reject("DUPLICATE-ID",lambda d:d["learners"].append(copy.deepcopy(d["learners"][0])))
    reject("ORPHAN-EVIDENCE",lambda d:d["assessments"][0]["ratings"][0]["evidence_ids"].append("ABSENT"))
    reject("CHANGED-HASH",lambda d:d["artifacts"][0].update(content="ALTERED"))
    reject("WRONG-PROGRAM",lambda d:d["artifacts"][0].update(program_id="OTHER"))
    reject("NO-INDEPENDENT-ASSESSOR",lambda d:d["assessors"][1].update(instruction_related=True))
    reject("CONFLICTED-ASSESSOR",lambda d:d["assessors"][1].update(conflict_resolved=False))
    reject("MISSING-SCENARIO",lambda d:d["assessments"][0]["scenario_ids"].pop())
    reject("UNREVIEWED-MAPPING",lambda d:d["mappings"][0].update(status="suggested",reviewer_ref=None),True)
    reject("MANIFEST-AMENDED",lambda d:d["packets"][0]["artifact_ids"].pop(),True)
    reject("SYNTHETIC-AS-ACTUAL",lambda d:d["packets"][0].update(purpose="actual_submission"))
    reject("UNSUPPORTED-PORTABILITY",lambda d:d["portability"][0].update(recognition_status="recognized"))
    def false_independence(d):
        freeze(d);mock_decision(d);d["credential_decisions"][0]["issuer_id"]=d["learners"][0]["provider_id"]
    reject("PROVIDER-AS-INDEPENDENT",false_independence)
    blank=validate(base,schema)
    assert all(v is None for v in blank["forecast"].values())
    results.append({"test_id":"UNKNOWN-COHORT-INPUTS","kind":"boundary","expected":"null forecast","actual":"null forecast","passed":True,"detail":"Unknowns do not become zero or fabricated workforce supply."})
    # Test-only actual-origin tagging verifies reporting de-duplicates attempts; no real learners exist.
    d=make_case(base,"LC02");a=d["assessments"][0];second=copy.deepcopy(a);second.update(assessment_id="SECOND",previous_attempt_id=a["assessment_id"]);d["assessments"].append(second)
    d["learners"][0]["origin"]="actual"
    for art in d["artifacts"]:art["origin"]="actual"
    report=validate(d,schema)["workforce_actuals"]
    assert report["unique_actual_participants"]==1 and report["demonstrated_learners"]==1
    results.append({"test_id":"REPORT-DEDUP-ATTEMPTS","kind":"synthetic_reporting_fixture","expected":"one test person across two attempts","actual":"one test person across two attempts","passed":True,"detail":"Artificial actual-origin tags used only in memory to exercise report branch; no such learner data exported."})
    return {"status":"passed","total":len(results),"passed":sum(r["passed"] for r in results),"results":results,"limits":["Synthetic fixtures exercise software rules, not human competence or credential acceptance.","No actual students, assessors, employers, submissions or external decisions.","No production storage, signature verification, identity service, access enforcement or live authority integration."]}

if __name__ == "__main__":
    root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
    base=json.loads((root/"workforce_efile.dataset.json").read_text(encoding="utf-8"))
    schema=json.loads((root/"workforce_efile.schema.json").read_text(encoding="utf-8"))
    result=run(base,schema)
    print(json.dumps(result,indent=2))
