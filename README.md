# ITT AI RAG CI/CD POC

GitHub Actions -> Azure Container Apps (DEV -> PROD approval) with a Python RAG API using an Azure OpenAI chat deployment and Azure AI Search. A Fabric Lakehouse PDF is processed by a Fabric notebook, chunked, embedded, and indexed. The application uses the model endpoint hosted in Azure AI Foundry; **this is a custom RAG agent API, not a managed Foundry Agent Service agent**. This distinction is intentional so the sample can be deployed and tested with reproducible container releases.

## Prerequisites
- GitHub repository with GitHub Actions enabled and GitHub Environments `dev` and `prod` (configure required reviewers for `prod` where supported).
- Azure subscription and permissions to create resource groups, Container Apps, Container Registry, Azure AI Search, Log Analytics and managed identities.
- Existing Azure OpenAI resource/model deployments for chat and embeddings, and access from Container Apps and Fabric notebook. Configure model deployment names and endpoint via environment settings.
- Fabric Lakehouse with `Files/policies/password_policy.pdf`. The notebook runs in Fabric with an attached Lakehouse.
- Python 3.11 for local testing. No real secrets or real policy documents are included.

## Setup
1. Create separate resource groups `rg-itt-ai-dev` and `rg-itt-ai-prod` (or adjust GitHub environment vars). Provision using `az deployment group create -g <rg> -f infrastructure/main.bicep -p environment=dev` (similarly prod). Bicep provisions Search, Container Apps environment, ACR, Log Analytics and user-assigned managed identity. Container App is created by the workflow.
2. Create a Search index using `python search/create_index.py` after setting `SEARCH_ENDPOINT`, `SEARCH_ADMIN_KEY`, `SEARCH_INDEX`, `EMBEDDING_DIMENSIONS` (default 1536). Admin keys are for ingestion only.
3. Set notebook environment variables/secret retrieval (see `fabric/notebooks/process_password_policy.py`) and run it against the Lakehouse PDF. Do not commit secrets; prefer Fabric credential/Key Vault integration. The notebook uses Search admin key for indexing and Azure OpenAI key for embedding in this minimal POC.
4. Configure GitHub **environment variables** for each environment: `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID`, `RESOURCE_GROUP`, `ACR_NAME`, `CONTAINER_APP_NAME`, `CONTAINER_ENV_NAME`, `SEARCH_ENDPOINT`, `SEARCH_INDEX`, `AZURE_OPENAI_ENDPOINT`, `CHAT_DEPLOYMENT`, `AZURE_OPENAI_API_VERSION` (e.g. `2024-10-21`), `AZURE_OPENAI_KEY_SECRET_NAME` (not used by the workflow; see below). Configure environment **secrets**: `AZURE_OPENAI_API_KEY`, `SEARCH_QUERY_KEY`. OIDC federation must be set up for each GitHub environment subject (`repo:ORG/REPO:environment:dev` and `...:prod`). The identities need scoped access to the resource groups and ACR. For the simple POC workflow, it passes the secrets as Container App secret environment variables; for production, prefer Key Vault references and managed identities.
5. Configure GitHub repository Actions permissions and `prod` environment reviewers. Push a PR to run CI; merge to main to deploy DEV, test DEV, then pause for PROD approval and deploy the **same immutable image digest** to PROD.
6. Query `/ask` with JSON `{"question":"What is the minimum password length?"}`. The API returns an answer and source chunks. `/health` supports smoke tests.

## Local testing
```
python -m pip install -r requirements.txt
pytest -q
```

## Important operational notes
- The CI tests are deterministic unit tests; `tests/evaluation_dataset.json` is an example test set. The CD workflow runs a basic groundedness heuristic evaluation in DEV (not a comprehensive model safety evaluation). Replace with a robust evaluation service and release thresholds before production use.
- `infra/main.bicep` creates shared infrastructure in a single RG per environment. Ensure unique `prefix` values per environment and subscription; resource names have global constraints.
- The Fabric notebook extracts text from PDFs using `pypdf`; scanned PDFs require OCR, which is not included. The notebook reindexes the selected document chunks with stable IDs; deleting a document requires an explicit index cleanup strategy.
- Search query uses text search (not vector search) to keep runtime identity and SDK simple; embeddings are generated and stored for a later vector/hybrid retrieval upgrade. For a production-grade RAG implementation, enable hybrid vector retrieval, semantic ranking, document-level ACLs, and citations.
- Source ingestion is separate from code deployment. Production index content must be approved and indexed in the PROD environment before release.
- Secrets and policy content are excluded from Git. Lock down network exposure and use private endpoints and workload identities for production.
- Rollback: redeploy a previous image digest to Container Apps with `az containerapp update -g <rg> -n <app> --image <acr>.azurecr.io/itt-ai-api@sha256:<digest>`; restore compatible prompt/config and index version.
