import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOUNDRY = ROOT / "foundry-agent"


def test_agent_configuration():
    config = json.loads(
        (FOUNDRY / "config.json").read_text(
            encoding="utf-8"
        )
    )

    assert config.get("agent_name")
    assert config.get("model")


def test_agent_instructions():
    instructions = (
        FOUNDRY / "instructions.md"
    ).read_text(encoding="utf-8")

    assert instructions.strip()


def test_deployment_script_exists():
    assert (FOUNDRY / "deploy_agent.py").is_file()