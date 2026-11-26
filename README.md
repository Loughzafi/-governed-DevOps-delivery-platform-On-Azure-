# Governed Delivery Platform

A reference implementation of reusable Azure Pipelines for building, testing, packaging, and promoting application artifacts. The platform is the product; the small Python APIs are sample consumers, not a prescribed hosting architecture.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## Problem and role

Application teams often recreate pipeline logic, handle credentials inconsistently, and rebuild software between environments. This project demonstrates a shared pipeline contract that makes validation repeatable and carries one identifiable package through controlled environment deployments.

**Role:** portfolio reference implementation. The repository provides the sample services, shared pipeline templates, packaging tool, operational guidance, and evidence boundaries. It does not claim to be an already provisioned Azure landing zone or a production service.

## Architecture

```mermaid
flowchart LR
  PR[Pull request] --> Checks[Tests and package validation]
  Checks -->|merge to Devops or main| Build[Build one release ZIP]
  Build --> Artifact[Azure Pipeline Artifact\nZIP + SHA-256 manifest]
  Artifact --> Dev[Development environment]
  Dev --> Stage[Staging environment]
  Stage --> Prod[Production environment\napproval/check configured in Azure DevOps]
  Dev -. same pipeline artifact .-> Stage
  Stage -. same pipeline artifact .-> Prod
```

`pipelines/templates/stages/build-and-package.yml` is shared by the reference API and the second sample consumer. `pipelines/templates/stages/deploy-webapp.yml` downloads the published artifact and deploys it to Linux Azure App Services created by [the Bicep template](infra/main.bicep). Each deployment stage uses an Azure DevOps Environment so administrators can configure approvals and checks outside YAML.

The sample API uses Python's standard library and provides `/healthz` and `/version`. No database, customer data, or cloud resource is required to run its tests.

### Alternatives and scope decisions

- **Azure Pipelines rather than a hosting-specific platform:** this project's reusable delivery contract is the focus; App Service is only an example deployment adapter.
- **Standard-library API rather than a framework:** keeps the reference workload small and its local tests runnable without installing dependencies.
- **Pipeline artifact rather than rebuilding per environment:** each stage downloads the exact package produced by the build stage.
- **Bicep for hosting infrastructure, not DevOps organization setup:** one template provisions the three sample environments and shared monitoring; Azure DevOps projects, service connections, repository policies, and approval rules remain separately configured.
- **No canary/slot rollout in this slice:** it requires a suitable App Service plan and slot setup. Current deployments are sequential, with environment approvals and a documented previous-run redeployment procedure.

See [docs/architecture.md](docs/architecture.md) and [docs/decisions/0001-platform-scope.md](docs/decisions/0001-platform-scope.md) for details.

## Run and test locally

The sample uses Python 3.9+ syntax. The pipeline is configured for Python 3.12; local verification in this workspace used Python 3.13.3, so the pipeline runtime still needs an Azure run to verify it.

From the repository root in PowerShell:

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
python -m unittest discover -s samples\second_service\tests -v
python scripts\simulate_promotion.py
python scripts\simulate_promotion.py --service second_service
python -m reference_api.app
```

The reference API listens on `http://127.0.0.1:8000` by default. Check `http://127.0.0.1:8000/healthz` and `http://127.0.0.1:8000/version`. Set `PORT` to change the listening port. The second sample can be run with `python -m second_service.app` under the same `PYTHONPATH`.

Create a local release package and verify its recorded digest:

```powershell
python scripts\package.py --service reference_api --output dist --version local --commit working-tree
Get-FileHash dist\release.zip -Algorithm SHA256
Get-Content dist\release.json
```

The ZIP contains only the selected service and shared API code plus generated release metadata. `release.json` records its service, version, source commit, and SHA-256; the packaged metadata powers the API's `/version` endpoint. Local `working-tree` metadata is illustrative, not source-control provenance.

`simulate_promotion.py` builds one artifact, promotes that exact ZIP through three temporary local environment directories, starts the packaged API in each, and verifies health, version/commit identity, and artifact digest. This exercises the promotion contract locally; it is **not** an Azure deployment or a simulation of Azure's control plane.

## Azure Pipelines setup and deployment

1. Import the repository into Azure Repos or connect it to Azure Pipelines.
2. Create a pipeline using `azure-pipelines.yml`. To exercise the second consumer, create another pipeline whose YAML path is `pipelines/second-service.yml`.
3. Follow [.azure/pipeline-setup.md](.azure/pipeline-setup.md) to create the federated service connection and run the separate infrastructure pipeline. The [Bicep template](infra/main.bicep) creates the three Linux App Services and monitoring resources; inspect its `what-if` output and approve it before provisioning.
4. Copy the Bicep outputs into the application pipeline variables `dev-app-name`, `staging-app-name`, and `prod-app-name`.
5. Create Azure DevOps Environments named `development`, `staging`, and `production`. Configure required approvals/checks on staging and production in Azure DevOps before enabling releases.
6. Protect the main branch and require successful pull-request validation. Configure repository secret scanning and code/dependency scanning appropriate to the Azure DevOps organization and licensing.
7. Merge a change to the protected `Devops` default branch (or `main` if you later rename the default). Inspect the build artifact and SHA-256 manifest, then follow each deployment stage. PR builds and other branches cannot deploy; each deployment stage verifies the same package digest and deployed `/version` identity.

The infrastructure code and Azure DevOps pipeline setup are included, but Azure provisioning, hosted pipeline execution, environment approvals, security scanning configuration, and live deployment have **not** been verified in this workspace.

## Security and operations

- The sample has no third-party runtime dependencies, authentication, persistence, or sensitive data. It is intentionally not a production-ready public API.
- Bicep configures Application Insights connection strings and forwards App Service logs/metrics, but the sample has no Application Insights SDK instrumentation, so application traces are not currently emitted.
- Use protected branches, PR checks, Azure DevOps Environment approvals/checks, and least-privilege federated service connections. These controls must be configured in Azure DevOps; YAML alone cannot enforce organization policy or prevent an administrator bypass.
- Configure secret/dependency/code scanning in the repository or organization. The local test suite is not a security scanner, and a clean test run must not be presented as a security assessment.
- Keep environment-specific configuration in the target service or approved variable groups. Never commit secrets, tenant-specific identifiers, customer data, or raw operational logs.
- Check `/healthz` after deployment and `/version` to confirm the deployed release metadata. See [docs/runbooks/rollback.md](docs/runbooks/rollback.md) for failure response and redeployment guidance.
- Cost is not measured. The local tests/package flow has no Azure cost; Azure App Service, pipeline parallelism, registry, and scanning charges depend on the subscription, region, plan, and usage. Set budgets/alerts and remove separately provisioned resources when the lab is finished.

## Results, evidence, and limitations

**Verified in this workspace:** local unit/integration tests, package/digest checks, and the local three-environment promotion simulations for both services, when run as documented. Bicep resource schemas were checked, but no local Bicep compiler, Azure login, or subscription was available for validation. The infrastructure pipeline includes Bicep compilation and an ARM what-if step before an explicit approval gate and creation. See [docs/evidence/README.md](docs/evidence/README.md) for the evidence log and what remains unproven.

The repository does not yet include a measured baseline, a live Azure deployment/rollback demonstration, automated rollback trigger, canary/blue-green rollout, or verified second-service deployment. These remain targets, not accomplishments. Do not use résumé impact claims until runs and before/after measurements have been collected with dates and test conditions.

For next steps and tested scope, see the [acceptance checklist](docs/evidence/README.md) and [architecture notes](docs/architecture.md).

## Contributing and license

See [CONTRIBUTING.md](CONTRIBUTING.md) for local validation and pull-request expectations, and [SECURITY.md](SECURITY.md) for responsible vulnerability reporting. This project is licensed under the [MIT License](LICENSE).
