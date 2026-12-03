from __future__ import annotations

import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def test_opencode_json_tem_provider_local_e_mcp():
    config = json.loads((RAIZ / "opencode.json").read_text(encoding="utf-8"))

    assert config["$schema"] == "https://opencode.ai/config.json"
    assert config["instructions"] == ["AGENTS.md"]
    assert config["permissions"]
    assert config["providers"]["ollama"]["settings"]["baseURL"].endswith("/v1")
    assert "gemma4:12b" in config["providers"]["ollama"]["models"]
    assert config["mcp"]["servers"]["agentes-lab"]["type"] == "local"
    assert config["mcp"]["servers"]["context7"]["type"] == "remote"
