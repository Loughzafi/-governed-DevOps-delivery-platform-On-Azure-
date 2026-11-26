# Runbook: failed release and rollback

## Scope and prerequisites

This runbook covers a failed health check after a direct deployment to one App Service. It relies on Azure Pipeline run history and the `delivery-release` artifact from a prior successful run. It does not cover regional outage, data rollback, or infrastructure repair.

## Response

1. Stop promotion. A failed stage blocks its dependent stages; do not approve or manually bypass later stages.
2. Inspect the failed deployment and health-check logs. Do not copy unredacted logs into this repository.
3. Record the affected environment, failed pipeline run, last known-good run, and the SHA-256 values in both release manifests.
4. Queue the same pipeline definition against the last known-good source revision/run and select the affected Azure DevOps Environment. Confirm that the artifact being deployed is from that prior run and that its manifest digest matches the recorded known-good digest.
5. Complete the configured environment approvals. Verify `/healthz` and `/version`, and confirm the response identifies the restored release.
6. If recovery does not succeed, keep downstream promotions blocked and escalate to the service owner/Azure operator. Follow the service's incident process; do not disable environment checks to force deployment.
7. Record timestamps, artifact identities, actions, and observed outcome in the approved operational system. Sanitize any evidence before publication.

## Important limitation

The pipeline currently deploys directly and does not automate rollback or preserve an active/inactive slot. Re-running an earlier pipeline run must be validated in the Azure DevOps project before relying on it as a recovery procedure. No rollback has been executed or measured in this workspace.
