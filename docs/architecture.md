# Architecture and operating model

## Request path and release path

The API is a minimal, stateless HTTP process. `/healthz` reports process readiness; `/version` reports the service name and the `RELEASE_VERSION` / `SOURCE_COMMIT` environment values. It has no database, queue, external network call, or authentication and is not intended for sensitive or public production traffic.

Pull requests run the sample service tests and cannot deploy. The main pipeline packages Python source and shared API code into one ZIP, computes a SHA-256 digest, and publishes the ZIP and JSON manifest as a run-scoped Azure Pipeline Artifact. Three sequential deployment stages consume that artifact and target Linux App Services created by Bicep. Each stage checks both the archive digest and the live `/version` response against the manifest; no build or package step occurs between environments.

`scripts/simulate_promotion.py` exercises the artifact-promotion contract locally by extracting the same ZIP into three temporary directories, launching each packaged service, and verifying health and release identity. This is a local integration simulation only, not a substitute for Azure `what-if`, deployment, or hosted pipeline runs.

The Bicep template configures per-environment Application Insights resources and attaches their connection strings, but the standard-library API does not have SDK instrumentation. App Service platform logs and metrics are forwarded to Log Analytics; application traces are not currently produced.

## Identity, trust boundaries, and failure handling

- Azure credentials are supplied by an Azure Resource Manager service connection at runtime. Use workload identity federation and minimum required resource scope where supported; this repository contains no credential values.
- Azure DevOps Environments are approval/check boundaries. Create and protect them in the project UI; a YAML `environment` reference does not itself configure reviewers or checks.
- App Service configuration and service connection permissions belong to the owning Azure DevOps/Azure administrators. Network restrictions and TLS settings must be applied to the target services; this sample does not configure them.
- The pipeline smoke-checks `/healthz` after each deployment and fails the stage after bounded retries. A failure blocks later dependent stages. This does not automatically restore the previous release.
- To recover, identify the prior successful run and its artifact digest, then redeploy that run to the affected environment under the normal environment checks. See [the rollback runbook](runbooks/rollback.md).

## Deployment strategy and lifecycle

Deployments are sequential direct updates to three App Services sharing one Basic Linux plan. Canary, blue/green, slot swaps, and automated rollback are out of scope for this first slice. The `infra/main.bicep` template provisions hosting and monitoring resources; Azure DevOps project configuration remains a manual setup boundary.

An operator is responsible for federated service connection setup, environment approvals, branch policies, network/access policy, Azure budgets, and resource deletion. The Bicep deployment pipeline can create a resource group and the platform resources in it, but it does not create Azure DevOps projects, repositories, service connections, pipelines, or environment checks.

## Validation boundaries

Local tests exercise the HTTP health/version/not-found behavior and second consumer identity. The package and promotion simulation verify manifest integrity and API release identity across three local environments. Bicep APIs/properties were checked against Azure schemas, but no Bicep compilation or Azure deployment/what-if was possible here. Azure task execution, approvals, network controls, production behavior, recovery time, and cloud costs remain unverified until run in a configured Azure DevOps project and subscription.
