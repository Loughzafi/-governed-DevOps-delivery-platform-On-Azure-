# Infrastructure deployment

`main.bicep` deploys the Azure hosting and monitoring resources for the reference service. Use it through `pipelines/infra-deploy.yml` or deploy it to an existing resource group with Azure CLI:

```powershell
az deployment group what-if `
  --resource-group <lab-resource-group> `
  --template-file infra/main.bicep `
  --parameters @infra/main.parameters.json

az deployment group create `
  --resource-group <lab-resource-group> `
  --name delivery-platform-lab `
  --template-file infra/main.bicep `
  --parameters @infra/main.parameters.json
```

Review the `what-if` output before creating resources. Set the `location` parameter to a region with quota/availability for the chosen SKUs. The `B1` Linux plan is billable and shared by three applications to limit the number of plans. The Log Analytics workspace has a one-GB/day ingestion cap by default, but this is not a hard cap on all Azure monitoring charges.

The template creates:

- One Linux App Service Plan (default `B1`).
- Three Linux Python 3.12 App Services for development, staging, and production.
- Three app-scoped user-assigned managed identities, with no unnecessary data-plane role assignments.
- Three Application Insights components and one Log Analytics workspace.
- Diagnostic settings forwarding App Service logs and metrics to Log Analytics.

HTTPS-only, minimum TLS 1.2, FTPS disabled, CORS allow-list parameter, and no credentials in template files are configured. The API remains publicly reachable and unauthenticated; do not use this sample for sensitive data or production traffic without adding authentication, network controls, and an appropriate rollout strategy.

Bicep cannot provision Azure DevOps organization configuration (service connections, pipelines, approvals, or branch rules). Follow [.azure/pipeline-setup.md](../.azure/pipeline-setup.md).

Application Insights connection strings are injected as environment settings, but the sample API does not include Application Insights SDK instrumentation; App Service platform logs and metrics are forwarded, while application traces are not emitted.

## Validation status

Resource API versions and property shapes were checked against the Azure Bicep schema and Microsoft Learn references. The standalone Bicep compiler could not be obtained in this workspace; compile, `what-if`, and deployment remain unverified locally. The infrastructure pipeline compiles the template and runs `what-if` before the manual approval and deployment stages. No Azure credentials or subscriptions are currently available to this session.
