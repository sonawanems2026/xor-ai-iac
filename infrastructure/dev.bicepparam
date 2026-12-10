using './main.bicep'

param location = 'eastus'

param resources = {
  containerRegistry: {
    existing: true
    name: 'POCSRE'
    resourceGroup: 'rg-ManojS'
  }
  logAnalytics: {
    existing: true
    name: 'law-sre-poc'
    resourceGroup: 'rg-ManojS'
  }
  aiSearch: {
    name: 'srch-itt-ai-dev-001'
    sku: 'basic'
  }
  containerAppEnvironment: {
    name: 'cae-itt-ai-dev-001'
  }
  keyVault: {
    name: 'kv-itt-ai-dev-001'
  }
  applicationInsights: {
    name: 'appi-itt-ai-dev-001'
  }
}
