"""Generate a fully fictional, reproducible enterprise knowledge corpus."""
import csv, random
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "data" / "documents"
DOCS.mkdir(parents=True, exist_ok=True)
random.seed(17)
services = [
("SVC-001","Identity Gateway","TEAM-01","Platform Identity"),("SVC-002","Payment Orchestrator","TEAM-02","Commerce Core"),
("SVC-003","Order Manager","TEAM-02","Commerce Core"),("SVC-004","Cart Service","TEAM-03","Shopping Experience"),
("SVC-005","Catalog API","TEAM-03","Shopping Experience"),("SVC-006","Inventory Ledger","TEAM-04","Supply Systems"),
("SVC-007","Shipping Coordinator","TEAM-04","Supply Systems"),("SVC-008","Notification Hub","TEAM-05","Customer Communications"),
("SVC-009","Customer Profile","TEAM-01","Platform Identity"),("SVC-010","Search Gateway","TEAM-03","Shopping Experience"),
("SVC-011","Pricing Engine","TEAM-02","Commerce Core"),("SVC-012","Tax Calculator","TEAM-02","Commerce Core"),
("SVC-013","Fraud Scorer","TEAM-06","Risk and Trust"),("SVC-014","Returns Portal","TEAM-04","Supply Systems"),
("SVC-015","Analytics Collector","TEAM-05","Customer Communications"),("SVC-016","Media Processor","TEAM-03","Shopping Experience"),
("SVC-017","API Edge","TEAM-01","Platform Identity"),("SVC-018","Feature Flagger","TEAM-01","Platform Identity"),
("SVC-019","Email Dispatcher","TEAM-05","Customer Communications"),("SVC-020","Warehouse Adapter","TEAM-04","Supply Systems"),
("SVC-021","Subscription Manager","TEAM-02","Commerce Core"),("SVC-022","Audit Stream","TEAM-06","Risk and Trust"),
("SVC-023","Risk Rules","TEAM-06","Risk and Trust"),("SVC-024","Session Store","TEAM-01","Platform Identity")]
teams = {"TEAM-01":"Platform Identity","TEAM-02":"Commerce Core","TEAM-03":"Shopping Experience","TEAM-04":"Supply Systems","TEAM-05":"Customer Communications","TEAM-06":"Risk and Trust"}
deps = {"SVC-002":["SVC-001","SVC-013","SVC-012"],"SVC-003":["SVC-002","SVC-006","SVC-008"],"SVC-004":["SVC-005","SVC-009"],"SVC-005":["SVC-016"],"SVC-007":["SVC-006","SVC-008"],"SVC-009":["SVC-001","SVC-024"],"SVC-010":["SVC-005"],"SVC-011":["SVC-012"],"SVC-013":["SVC-023","SVC-001"],"SVC-014":["SVC-003","SVC-007"],"SVC-017":["SVC-001","SVC-018"],"SVC-019":["SVC-008"],"SVC-020":["SVC-006"],"SVC-021":["SVC-002","SVC-009"],"SVC-022":["SVC-023"],"SVC-023":["SVC-022"],"SVC-024":["SVC-001"]}
rows=[]
for sid,name,tid,tname in services:
    rows.append({"service_id":sid,"service_name":name,"team_id":tid,"team_name":tname,"depends_on":"|".join(deps.get(sid,[])),"source_doc":f"service_{sid.lower().replace('-','_')}_catalog"})
with (ROOT/"data"/"service_catalog.csv").open("w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)

def write(doc_id,title,kind,access,body):
    (DOCS/f"{doc_id}.md").write_text(f"# {title}\n<!-- type={kind}; access={access} -->\n\n{body.strip()}\n",encoding="utf-8")

# 24 service catalog descriptions + 24 runbooks = 48 documents
for sid,name,tid,tname in services:
    dependencies=deps.get(sid,[])
    dep_text=', '.join(dependencies) if dependencies else 'no declared upstream service dependencies'
    write(f"service_{sid.lower().replace('-','_')}_catalog",f"Service catalog: {name}","catalog","engineer",
          f"Service ID: {sid}. Service name: {name}. Owning team: {tname} ({tid}). Upstream dependencies: {dep_text}. The service owner is the accountable team for operational readiness, release approval and incident coordination. Changes that alter API contracts require owner review and a linked change record. The service is part of the fictional AcmeCloud commerce platform.")
    write(f"runbook_{sid.lower().replace('-','_')}",f"Runbook: {name}","runbook","engineer",
          f"Service ID: {sid}. Owner: {tname} ({tid}). Purpose: operate {name} safely. Before release, verify unit and integration tests, check dashboards for error rate and p95 latency, confirm rollback artifact and notify dependent service owners. If an upstream dependency is degraded, pause rollout and obtain approval from the owner of {sid} and the affected dependency owner. For a severity-1 incident, page {tname}, preserve trace IDs, and use the last known-good deployment for rollback. Never disable authentication, audit logging or fraud controls to restore availability. Record the decision and evidence in the incident timeline.")

# 24 operational knowledge docs
for i in range(1,43):
    sid,name,tid,tname=services[(i-1)%len(services)]
    topics=["release checklist","rollback procedure","on-call handoff","SLO and alert thresholds","dependency change policy","incident communication"]
    topic=topics[(i-1)%len(topics)]
    write(f"ops_{i:03d}",f"{name}: {topic}","runbook","engineer",
          f"This operational note covers the {topic} for {name} ({sid}), owned by {tname} ({tid}). The service target is 99.9 percent monthly availability. Alert when the five-minute error rate exceeds 2 percent or p95 latency exceeds 800 milliseconds for ten minutes. During a release, deploy to 10 percent of traffic, observe for fifteen minutes, then progress to 50 and 100 percent only if error rate and latency remain within thresholds. Roll back when the error rate doubles from baseline or a critical dependency fails. Document the change, approver, deployment identifier and rollback outcome. Dependencies must be healthy before rollout.")

# 18 incidents with explicit affected service IDs
incident_pairs=[("SVC-002","SVC-001"),("SVC-003","SVC-006"),("SVC-013","SVC-023"),("SVC-007","SVC-008"),("SVC-009","SVC-024"),("SVC-010","SVC-005")]
for i in range(1,19):
    a,b=incident_pairs[(i-1)%len(incident_pairs)]
    write(f"incident_{i:03d}",f"Incident INC-{1000+i}: dependency degradation","incident","engineer",
          f"Incident ID: INC-{1000+i}. Affected services: {a} and {b}. A dependency timeout increased request failures. The primary service owner must coordinate mitigation with the dependency owner before resuming deployment. First response: stop progressive rollout, compare traces and error budgets, and restore the last known-good version if the dependency remains unhealthy. Resolution requires a green synthetic check, stable p95 latency for fifteen minutes, and a post-incident review. The incident commander records timeline, customer impact and follow-up actions.")

# 12 restricted leadership / risk policy documents
for i in range(1,13):
    write(f"leadership_{i:03d}",f"Leadership policy note {i:02d}","policy","manager",
          f"Restricted manager guidance {i:02d}: release exceptions involving customer data, payment authorization or identity controls require written approval from the accountable service owner and the Risk and Trust team. A manager may review business impact and approve a scheduled maintenance window, but cannot override authentication, authorization, audit or fraud safeguards. Record approval reference and expiry. This document is visible only to the manager role.")

print(f"Generated {len(list(DOCS.glob('*.md')))} documents, {len(services)} services, {len(teams)} teams")
