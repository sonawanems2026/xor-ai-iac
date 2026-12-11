import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

endpoint = (
    "https://aif-itt-ai-dev-001.services.ai.azure.com"
    "/api/projects/itt-password-policy-dev"
)

agent_name = "itt-password-policy-agent-cicd-test"

with (
    DefaultAzureCredential() as credential,
    AIProjectClient(
        endpoint=endpoint,
        credential=credential,
        allow_preview=True
    ) as client
):

    agent = client.agents.get(agent_name=agent_name)

    print("Agent:", agent.name)
    print("Latest version:", agent.versions.latest.version)

    latest = client.agents.get_version(
        agent_name=agent_name,
        agent_version=str(agent.versions.latest.version)
    )

    print("\nLatest deployed instructions:")
    print(latest.definition.instructions)