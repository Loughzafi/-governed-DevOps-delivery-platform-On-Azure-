# Evidence log and acceptance status

This file distinguishes implemented behavior from cloud-dependent targets. Update it only with actual run identifiers, dates, test conditions, and scrubbed evidence. Never publish credentials, tenant-specific identifiers, customer data, or unredacted logs.

## Current status

| Requirement | Status | Evidence / remaining work |
|---|---|---|
| Shared pipeline template used by a reference service | Implemented; Azure run unverified | `azure-pipelines.yml` references `build-and-package.yml` |
| Second sample service consumes the template | Implemented; Azure run unverified | `pipelines/second-service.yml` |
| Tests and release package with digest manifest | Locally verified 2026-11-26 | Python 3.13.3; 7 tests passed; both sample ZIPs and manifest SHA-256 values verified |
| Same package promoted across environments | Locally simulated; Azure behavior unverified | `scripts/simulate_promotion.py` starts the packaged app in three isolated local directories and checks digest, health, and `/version` identity |
| Bicep infrastructure for three environments | Implemented; compile/deploy unverified | `infra/main.bicep`; schema checked, Bicep CLI unavailable |
| Production approval/check | Requires Azure DevOps configuration | Create protected `production` Environment checks |
| Credential protection | Configuration requirement, not repo-enforced | Configure federated service connection and branch/repository policies |
| Health check after deployment | Defined; cloud behavior unverified | Deployment template calls `/healthz` |
| Failure detection and safe rollback | Runbook defined; rollback unexecuted | Validate previous-run redeployment in a test environment |
| Canary/blue-green | Not implemented | Requires target architecture and availability requirements |
| Baseline/outcome measurement | Not measured | Capture comparable durations/manual steps with dated conditions |
| Cloud cost | Not measured | Record resource plan, region, usage, budget/alerts before provisioning |

## Local results

- **2026-11-26, Python 3.13.3:** reference API and second-service suites passed (7 tests total).
- **2026-11-26, Python 3.13.3:** reference and second-service ZIPs were created; package contents and each computed SHA-256 matched `release.json`. Temporary packages were removed after verification.
- **2026-11-26:** all five pipeline YAML files parsed locally with PyYAML. This checks YAML syntax only; Azure Pipelines task/schema validation is still pending.
- **2026-11-26, Python 3.13.3:** both reference and second-service packages passed the local development/staging/production simulation; each environment reported the same digest per run and the expected release identity.
- **Not run:** Azure Pipelines, Azure deployment/what-if, approval checks, security scanning, rollback, or cost measurement.

## Cloud evidence template

For each Azure run, record the date, sanitized pipeline run ID, source revision, artifact SHA-256, target environment, approval/check outcome, health-check outcome, and any rollback result. Store screenshots or logs only after scrubbing secrets, tenant-specific identifiers, and personal/customer data.
