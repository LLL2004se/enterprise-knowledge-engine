# Runbook: Fraud Scorer
<!-- type=runbook; access=engineer -->

Service ID: SVC-013. Owner: Risk and Trust (TEAM-06). Purpose: operate Fraud Scorer safely. Before release, verify unit and integration tests, check dashboards for error rate and p95 latency, confirm rollback artifact and notify dependent service owners. If an upstream dependency is degraded, pause rollout and obtain approval from the owner of SVC-013 and the affected dependency owner. For a severity-1 incident, page Risk and Trust, preserve trace IDs, and use the last known-good deployment for rollback. Never disable authentication, audit logging or fraud controls to restore availability. Record the decision and evidence in the incident timeline.
