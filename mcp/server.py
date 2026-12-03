#!/usr/bin/env python3
"""Servidor MCP do agentes-lab (stdio, SDK oficial `mcp` 2.x)."""

from __future__ import annotations

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from agentes_lab import mcp_tools  # noqa: E402
from mcp.server import MCPServer  # noqa: E402

mcp = MCPServer("agentes-lab")


@mcp.tool()
def listar_tarefas(pendentes: bool = False) -> list[dict]:
    """Lista as tarefas do CLI. Use pendentes=True para filtrar (ver BUG-2)."""
    return mcp_tools.listar_tarefas(pendentes=pendentes)


@mcp.tool()
def rodar_testes() -> dict:
    """Roda a suite pytest do projeto e devolve ok, codigo e um resumo curto."""
    return mcp_tools.rodar_testes()


@mcp.tool()
def info_projeto() -> dict:
    """Retorna versao, modulos, comandos e bugs intencionais do agentes-lab."""
    return mcp_tools.info_projeto()


@mcp.resource("agentes-lab://projeto")
def resumo_projeto() -> str:
    """Resumo markdown do projeto, para leitura passiva como contexto."""
    info = mcp_tools.info_projeto()
    return (
        f"# {info['nome']} v{info['versao']}\n"
        f"- Python: {info['python_atual']} (minimo {info['python_minimo']})\n"
        f"- Modulos: {', '.join(info['modulos'])}\n"
        f"- Bugs intencionais: {', '.join(info['bugs_intencionais'])}\n"
        f"- Fonte: {info['fonte_bugs']}\n"
    )


@mcp.prompt()
def revisar_tarefas() -> str:
    """Prompt reutilizavel para revisar o app de tarefas."""
    return (
        "Revise src/agentes_lab/tarefas.py e tests/test_tarefas.py. "
        "Aponte bugs, regressoes e testes ausentes. Nao edite arquivos. "
        "Responda em no maximo 10 linhas, citando arquivo e linha."
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
