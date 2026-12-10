targetScope = 'resourceGroup'

param location string = resourceGroup().location
param resources object

// =====================================================
// EXISTING AZURE RESOURCES
// =====================================================

// Existing Azure Container Registry
resource acr 'Microsoft.ContainerRegistry/registries@2023-07-01' existing = {
  name: resources.containerRegistry.name
  scope: resourceGroup(resources.containerRegistry.resourceGroup)
}

// Existing Log Analytics Workspace
resource law 'Microsoft.OperationalInsights/workspaces@2023-09-01' existing = {
  name: resources.logAnalytics.name
  scope: resourceGroup(resources.logAnalytics.resourceGroup)
}

// Existing Azure AI Search
resource search 'Microsoft.Search/searchServices@2023-11-01' existing = {
  name: resources.aiSearch.name
  scope: resourceGroup(resources.aiSearch.resourceGroup)
}

// Existing Container Apps Environment
resource containerEnv 'Microsoft.App/managedEnvironments@2024-03-01' existing = {
  name: resources.containerAppEnvironment.name
  scope: resourceGroup(resources.containerAppEnvironment.resourceGroup)
}

// Existing Azure Key Vault
resource keyVault 'Microsoft.KeyVault/vaults@2023-07-01' existing = {
  name: resources.keyVault.name
  scope: resourceGroup(resources.keyVault.resourceGroup)
}

// Existing Application Insights
resource appInsights 'Microsoft.Insights/components@2020-02-02' existing = {
  name: resources.applicationInsights.name
  scope: resourceGroup(resources.applicationInsights.resourceGroup)
}


// =====================================================
// NEW MICROSOFT FOUNDRY RESOURCES
// =====================================================

module foundry './modules/foundry.bicep' = {
  name: 'deploy-itt-foundry-dev'

  params: {
    location: location
    config: resources.foundry
  }
}


// =====================================================
// OUTPUTS
// =====================================================

// Existing Resources

output acrLoginServer string = acr.properties.loginServer

output logAnalyticsId string = law.id

output searchEndpoint string = 'https://${search.name}.search.windows.net'

output searchIndexName string = resources.aiSearch.indexName

output containerEnvironmentName string = containerEnv.name

output keyVaultName string = keyVault.name

output appInsightsConnectionString string = appInsights.properties.ConnectionString


// New Foundry Resources

output foundryName string = foundry.outputs.foundryName

output foundryResourceId string = foundry.outputs.foundryResourceId

output foundryProjectId string = foundry.outputs.projectResourceId

output chatDeploymentName string = foundry.outputs.chatDeploymentName

output embeddingDeploymentName string = foundry.outputs.embeddingDeploymentName
