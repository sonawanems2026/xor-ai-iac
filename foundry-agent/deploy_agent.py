"""
Idempotent deployment of an Azure AI Foundry agent.

Behavior:
1. Create agent if it does not exist.
2. Skip deployment if configuration is unchanged.
3. Create a new version if model or instructions change.
4. Preserve existing tools and knowledge connections.
"""

import json
import os

from pathlib import Path

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition

from azure.core.exceptions import ResourceNotFoundError
from azure.identity import DefaultAzureCredential


# --------------------------------------------------
# Configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

CONFIG_FILE = BASE_DIR / "config.json"
INSTRUCTIONS_FILE = BASE_DIR / "instructions.md"


def load_configuration():

    with open(CONFIG_FILE, "r", encoding="utf-8") as file:
        config = json.load(file)

    instructions = INSTRUCTIONS_FILE.read_text(
        encoding="utf-8"
    ).strip()

    endpoint = os.environ["AZURE_AI_PROJECT_ENDPOINT"]

    agent_name = config["agent_name"]

    model = os.getenv(
        "AZURE_AI_MODEL_DEPLOYMENT_NAME",
        config["model"]
    )

    if not all([endpoint, agent_name, model, instructions]):
        raise ValueError(
            "Endpoint, agent name, model and instructions "
            "must not be empty."
        )

    return endpoint, agent_name, model, instructions


# --------------------------------------------------
# Find existing agent
# --------------------------------------------------

def get_existing_agent(project_client, agent_name):

    try:

        agent = project_client.agents.get(
            agent_name=agent_name
        )

        print(f"Existing agent found: {agent_name}")

        return agent

    except ResourceNotFoundError:

        print(f"Agent does not exist: {agent_name}")

        return None


# --------------------------------------------------
# Deploy agent
# --------------------------------------------------

def deploy_agent():

    endpoint, agent_name, model, instructions = (
        load_configuration()
    )

    print("Starting Foundry Agent Deployment")

    print(f"Agent Name: {agent_name}")
    print(f"Model: {model}")

    with (
        DefaultAzureCredential() as credential,

        AIProjectClient(
            endpoint=endpoint,
            credential=credential,
            allow_preview=True
        ) as project_client
    ):

        existing_agent = get_existing_agent(
            project_client,
            agent_name
        )

        # ------------------------------------------
        # Scenario 1: Create new agent
        # ------------------------------------------

        if existing_agent is None:

            print("Creating new Foundry agent...")

            desired_definition = PromptAgentDefinition(
                model=model,
                instructions=instructions
            )

            deployment_action = "CREATED"

        # ------------------------------------------
        # Scenario 2: Existing agent
        # ------------------------------------------

        else:

            latest_version = existing_agent.versions.latest

            if latest_version is None:
                raise RuntimeError(
                    "Existing agent has no latest version."
                )

            current_agent = (
                project_client.agents.get_version(
                    agent_name=agent_name,
                    agent_version=str(
                        latest_version.version
                    )
                )
            )

            current_definition = current_agent.definition

            # Only update prompt agents
            if current_definition.kind != "prompt":

                raise RuntimeError(
                    "Existing agent is not a prompt agent."
                )

            # --------------------------------------
            # Compare configuration
            # --------------------------------------

            model_unchanged = (
                current_definition.model == model
            )

            instructions_unchanged = (
                current_definition.instructions
                == instructions
            )

            if model_unchanged and instructions_unchanged:

                print(
                    "No configuration changes detected."
                )

                print(
                    "Skipping agent deployment."
                )

                print(
                    f"Current Version: "
                    f"{current_agent.version}"
                )

                return

            print(
                "Configuration changes detected."
            )

            # Preserve existing tools and settings
            desired_definition = current_definition

            desired_definition.model = model
            desired_definition.instructions = instructions

            deployment_action = "UPDATED"

        # ------------------------------------------
        # Dry-run support
        # ------------------------------------------

        dry_run = os.getenv(
            "FOUNDRY_DRY_RUN",
            "false"
        ).lower() in ("true", "1", "yes")

        if dry_run:

            print("DRY RUN ENABLED")

            print(
                f"Action: {deployment_action}"
            )

            print(
                "No changes were deployed."
            )

            return

        # ------------------------------------------
        # Create new agent version
        # ------------------------------------------

        deployed_agent = (
            project_client.agents.create_version(
                agent_name=agent_name,
                definition=desired_definition
            )
        )

        print("--------------------------------")

        print("Deployment Successful")

        print(
            f"Action: {deployment_action}"
        )


        print(f"Version: {deployed_agent.version}")
        print(f"Agent ID: {deployed_agent.id}")
        print("--------------------------------")


if __name__ == "__main__":
    deploy_agent()
    