# Azure DevOps pipeline setup

## One-time Azure DevOps setup

1. Import this repository into Azure Repos or connect it to Azure Pipelines.
2. Create an Azure Resource Manager service connection using workload identity federation. Limit its role assignments to the lab resource group where possible. If you want the pipeline to create the resource group, set `createResourceGroup=true` and grant the connection permission to create groups at the subscription scope. For least privilege, pre-create the group and leave `createResourceGroup=false`.
3. Configure the `azureServiceConnection` variable on the infrastructure pipeline and the `azure-service-connection` variable on the application pipeline with the service connection name.
4. Create `development`, `staging`, and `production` Azure DevOps Environments. Put approval/check policies on staging and production before deploying.
5. The GitHub repository currently uses `Devops` as its default branch. Protect that branch and require PR validation. The pipeline also accepts `main` if you later change the default branch. Deployment stages explicitly exclude pull-request builds and all other branches.

## Infrastructure pipeline

Create a pipeline using `pipelines/infra-deploy.yml`. Set `resourceGroupName` to the lab resource group and `location` to a region where the selected App Service and monitoring SKUs are available. Optionally set `createResourceGroup=true` if the connection has subscription-level permission to create it. Queue this pipeline manually.

The pipeline compiles `infra/main.bicep`, runs ARM `what-if`, pauses for manual review/approval, and then deploys it with `infra/main.parameters.json`. The Bicep template creates one shared Linux App Service plan, three environment-specific Web Apps, one user-assigned managed identity per app, three Application Insights components, and a shared capped Log Analytics workspace. `B1` is the default dedicated plan and incurs Azure charges. Choose a test subscription and review the output before approving.

The pipeline prints Bicep outputs, including `webAppNames` in development/staging/production order. Copy these names into the application pipeline variables:

- `dev-app-name`
- `staging-app-name`
- `prod-app-name`

The Bicep template cannot create Azure DevOps projects, Git repositories, pipeline definitions, service connections, Environment approval rules, or branch policies. Those remain explicit Azure DevOps setup steps.

## Application pipeline

Create a second pipeline using `azure-pipelines.yml`. It tests and packages the reference service for PRs and the `Devops` / `main` branches. Only commits to those branches run deployment stages. The three deployment stages download the same run artifact, verify its SHA-256 against `release.json`, deploy it, and confirm the live `/version` metadata matches that manifest.

To prove the shared build template with the second sample, create an additional pipeline using `pipelines/second-service.yml`. It builds/tests/packages the second service without deploying it.

## Cleanup

Review current resources and cost in Azure before removal. Deleting the lab resource group deletes the resources created inside it. Remove only the dedicated lab group after confirming it contains no unrelated resources. Pipeline service connections and Azure DevOps configuration are separate and must be removed separately if no longer needed.
