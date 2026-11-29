# Incident INC-1012: dependency degradation
<!-- type=incident; access=engineer -->

Incident ID: INC-1012. Affected services: SVC-010 and SVC-005. A dependency timeout increased request failures. The primary service owner must coordinate mitigation with the dependency owner before resuming deployment. First response: stop progressive rollout, compare traces and error budgets, and restore the last known-good version if the dependency remains unhealthy. Resolution requires a green synthetic check, stable p95 latency for fifteen minutes, and a post-incident review. The incident commander records timeline, customer impact and follow-up actions.
