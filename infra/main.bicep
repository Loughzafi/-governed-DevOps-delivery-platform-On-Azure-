targetScope = 'resourceGroup'

@description('Azure region for the app plan and monitoring resources. Defaults to the resource group region.')
param location string = resourceGroup().location

@description('Stable environment name seed to separate lab deployments in one resource group.')
@minLength(2)
@maxLength(15)
param environmentName string = 'delivery'

@description('Basic shared Linux App Service plan size. B1 is the lowest dedicated tier and is billable.')
@allowed([
  'B1'
  'B2'
  'B3'
])
param appServiceSkuName string = 'B1'

@description('Daily Log Analytics ingestion cap in GB. Actual charges still depend on service pricing and usage.')
@minValue(1)
@maxValue(100)
param dailyQuotaGb int = 1

@description('Browser origins allowed by each Web App. Keep empty unless a browser client needs cross-origin access.')
param corsAllowedOrigins array = []

@description('Additional resource tags.')
param additionalTags object = {}

var environmentNames = [
  'development'
  'staging'
  'production'
]

var environmentSuffixes = [
  'dev'
  'stage'
  'prod'
]

var resourceToken = uniqueString(subscription().id, resourceGroup().id, location, environmentName)

var commonTags = union(additionalTags, {
  project: 'governed-delivery-platform'
  managedBy: 'bicep'
})

resource logWorkspace 'Microsoft.OperationalInsights/workspaces@2025-02-01' = {
  name: 'azlaw${resourceToken}'
  location: location
  properties: {
    sku: {
      name: 'PerGB2018'
    }
    retentionInDays: 30
    workspaceCapping: {
      dailyQuotaGb: dailyQuotaGb
    }
  }
  tags: commonTags
}

resource insights 'Microsoft.Insights/components@2020-02-02' = [for (environment, index) in environmentNames: {
  name: 'azai${resourceToken}${environmentSuffixes[index]}'
  location: location
  kind: 'web'
  properties: {
    Application_Type: 'web'
    WorkspaceResourceId: logWorkspace.id
    RetentionInDays: 30
    SamplingPercentage: 50
  }
  tags: union(commonTags, {
    environment: environment
  })
}]

resource appServicePlan 'Microsoft.Web/serverfarms@2024-11-01' = {
  name: 'azasp${resourceToken}'
  location: location
  kind: 'linux'
  sku: {
    name: appServiceSkuName
    tier: 'Basic'
    size: appServiceSkuName
    family: 'B'
    capacity: 1
  }
  properties: {
    reserved: true
  }
  tags: commonTags
}

resource appIdentities 'Microsoft.ManagedIdentity/userAssignedIdentities@2024-11-30' = [for (environment, index) in environmentNames: {
  name: 'azmi${resourceToken}${environmentSuffixes[index]}'
  location: location
  tags: union(commonTags, {
    environment: environment
  })
}]

resource webApps 'Microsoft.Web/sites@2024-11-01' = [for (environment, index) in environmentNames: {
  name: 'azapp${resourceToken}${environmentSuffixes[index]}'
  location: location
  kind: 'app,linux'
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: {
      '${appIdentities[index].id}': {}
    }
  }
  properties: {
    serverFarmId: appServicePlan.id
    httpsOnly: true
    clientAffinityEnabled: false
    publicNetworkAccess: 'Enabled'
    siteConfig: {
      linuxFxVersion: 'PYTHON|3.12'
      appCommandLine: 'python -m reference_api.app'
      alwaysOn: true
      ftpsState: 'Disabled'
      minTlsVersion: '1.2'
      scmMinTlsVersion: '1.2'
      http20Enabled: true
      webSocketsEnabled: false
      cors: {
        allowedOrigins: corsAllowedOrigins
      }
      appSettings: [
        {
          name: 'SCM_DO_BUILD_DURING_DEPLOYMENT'
          value: 'true'
        }
        {
          name: 'PYTHONUNBUFFERED'
          value: '1'
        }
        {
          name: 'APPLICATIONINSIGHTS_CONNECTION_STRING'
          value: insights[index].properties.ConnectionString
        }
      ]
    }
  }
  tags: union(commonTags, {
    environment: environment
  })
}]

resource appDiagnostics 'Microsoft.Insights/diagnosticSettings@2021-05-01-preview' = [for (environment, index) in environmentNames: {
  name: 'azdg${resourceToken}${environmentSuffixes[index]}'
  scope: webApps[index]
  properties: {
    workspaceId: logWorkspace.id
    logAnalyticsDestinationType: 'Dedicated'
    logs: [
      {
        category: 'AppServiceHTTPLogs'
        enabled: true
      }
      {
        category: 'AppServiceConsoleLogs'
        enabled: true
      }
      {
        category: 'AppServiceAppLogs'
        enabled: true
      }
      {
        category: 'AppServicePlatformLogs'
        enabled: true
      }
    ]
    metrics: [
      {
        category: 'AllMetrics'
        enabled: true
      }
    ]
  }
}]

@description('Names to configure as dev-app-name, staging-app-name, and prod-app-name pipeline variables.')
output webAppNames array = [for (environment, index) in environmentNames: webApps[index].name]

@description('HTTPS base URLs for the three deployment environments.')
output webAppUrls array = [for (environment, index) in environmentNames: 'https://${webApps[index].properties.defaultHostName}']

@description('Shared App Service Plan name. All three applications share this plan to reduce lab resource count.')
output appServicePlanName string = appServicePlan.name

@description('Log Analytics workspace name shared by the three environments.')
output logAnalyticsWorkspaceName string = logWorkspace.name

@description('Application Insights component names, in development, staging, production order.')
output applicationInsightsNames array = [for (environment, index) in environmentNames: insights[index].name]

@description('A separate user-assigned identity is attached to each app. No data-plane role is granted because the sample has no Azure data dependency.')
output managedIdentityNames array = [for (environment, index) in environmentNames: appIdentities[index].name]
