# ITT AI Foundry Agent Deployment

This project provides idempotent deployment of
Azure AI Foundry agents using GitHub Actions.

## Architecture

GitHub Repository
    |
    v
GitHub Actions
    |
    v
Azure Authentication (OIDC)
    |
    v
Foundry Agent Deployment
    |
    v
Azure AI Foundry Agent
    |
    v
Azure AI Search
    |
    v
Knowledge Base

## Prerequisites

1. Azure AI Foundry project
2. Model deployment
3. Azure AI Search service
4. Existing knowledge index
5. GitHub Actions workflow
6. Azure federated identity
7. Required Azure RBAC permissions

Note:
The deployment script does not create Azure AI Search
connections or indexes.

## Project Endpoint

https://aif-itt-ai-dev-001.services.ai.azure.com/api/projects/itt-password-policy-dev

## Install Dependencies

```powershell
pip install -r foundry/requirements.txt
```

## Authenticate to Azure

```powershell
az login
```

## Configure Environment

```powershell
$env:AZURE_AI_PROJECT_ENDPOINT = "https://aif-itt-ai-dev-001.services.ai.azure.com/api/projects/itt-password-policy-dev"
```

## Dry Run

```powershell
$env:FOUNDRY_DRY_RUN = "true"

python foundry/deploy_agent.py
```

## Disable Dry Run

```powershell
Remove-Item Env:FOUNDRY_DRY_RUN
```

## Deploy Agent

```powershell
python foundry/deploy_agent.py
```

## Deployment Behavior

### Agent Does Not Exist

Creates a new prompt agent.

### Agent Exists Without Changes

Skips deployment.

### Agent Configuration Changed

Creates a new agent version.

### Existing Knowledge Tools

Preserves existing agent definition settings.

## Limitations

- New agents do not automatically receive Azure AI Search tools.
- Only model and instructions are compared.
- Existing tool configuration is not reconciled with Git.
- Active-version selection is not managed.
- Parallel deployments should be serialized.
- Production deployment requires SDK and integration testing.