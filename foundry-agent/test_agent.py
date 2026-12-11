"""Smoke test for a new Foundry agent, including Copilot harness agents."""
import json
import os
from pathlib import Path

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

config = json.loads((Path(__file__).resolve().parent / 'config.json').read_text())
name = os.getenv('FOUNDRY_AGENT_NAME', config['agent_name'])
question = os.getenv('FOUNDRY_TEST_QUESTION', 'What is the minimum password length according to the password policy?')

with DefaultAzureCredential() as credential:
    with AIProjectClient(endpoint=os.environ['AZURE_AI_PROJECT_ENDPOINT'], credential=credential, allow_preview=True) as project:
        with project.get_openai_client(agent_name=name) as client:
            conversation = client.conversations.create()
            response = client.responses.create(conversation=conversation.id, input=[{'role': 'user', 'content': question}])
            print(response.output_text)
            if not response.output_text.strip():
                raise RuntimeError('Agent returned an empty answer')
