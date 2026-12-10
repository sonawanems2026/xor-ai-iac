param location string
param config object

// =====================================================
// MICROSOFT FOUNDRY ACCOUNT
// =====================================================

resource foundry 'Microsoft.CognitiveServices/accounts@2025-06-01' = {
  name: config.name
  location: location

  kind: 'AIServices'

  sku: {
    name: config.sku
  }

  identity: {
    type: 'SystemAssigned'
  }

  properties: {
    allowProjectManagement: true
    customSubDomainName: config.name
    publicNetworkAccess: 'Enabled'
    disableLocalAuth: false
  }
}


// =====================================================
// FOUNDRY PROJECT
// =====================================================

resource project 'Microsoft.CognitiveServices/accounts/projects@2025-06-01' = {
  parent: foundry

  name: config.projectName
  location: location

  identity: {
    type: 'SystemAssigned'
  }

  properties: {
    displayName: config.projectName
    description: 'ITT Password Policy AI Agent POC'
  }
}


// =====================================================
// CHAT MODEL DEPLOYMENT
// =====================================================

resource chatDeployment 'Microsoft.CognitiveServices/accounts/deployments@2025-06-01' = {
  parent: foundry

  name: config.models.chat.deploymentName

  sku: {
    name: config.models.chat.sku
    capacity: config.models.chat.capacity
  }

  properties: {
    model: {
      format: 'OpenAI'
      name: config.models.chat.modelName
      version: config.models.chat.modelVersion
    }
  }

  dependsOn: [
    project
  ]
}


// =====================================================
// EMBEDDING MODEL DEPLOYMENT
// =====================================================

resource embeddingDeployment 'Microsoft.CognitiveServices/accounts/deployments@2025-06-01' = {
  parent: foundry

  name: config.models.embedding.deploymentName

  sku: {
    name: config.models.embedding.sku
    capacity: config.models.embedding.capacity
  }

  properties: {
    model: {
      format: 'OpenAI'
      name: config.models.embedding.modelName
      version: config.models.embedding.modelVersion
    }
  }

  dependsOn: [
    chatDeployment
  ]
}

// =====================================================
// OUTPUTS
// =====================================================

output foundryName string = foundry.name

output foundryResourceId string = foundry.id

output projectName string = project.name

output projectResourceId string = project.id

output chatDeploymentName string = chatDeployment.name

output embeddingDeploymentName string = embeddingDeployment.name
