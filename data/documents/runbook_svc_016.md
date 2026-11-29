# Runbook: Media Processor
<!-- type=runbook; access=engineer -->

Service ID: SVC-016. Owner: Shopping Experience (TEAM-03). Purpose: operate Media Processor safely. Before release, verify unit and integration tests, check dashboards for error rate and p95 latency, confirm rollback artifact and notify dependent service owners. If an upstream dependency is degraded, pause rollout and obtain approval from the owner of SVC-016 and the affected dependency owner. For a severity-1 incident, page Shopping Experience, preserve trace IDs, and use the last known-good deployment for rollback. Never disable authentication, audit logging or fraud controls to restore availability. Record the decision and evidence in the incident timeline.
