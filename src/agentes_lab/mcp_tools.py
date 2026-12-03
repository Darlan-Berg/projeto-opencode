"""Funcoes puras expostas pelo servidor MCP.

Separadas do servidor para serem testaveis sem transporte MCP.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Any

from agentes_lab import tarefas

RAIZ = Path(__file__).resolve().parents[2]


def listar_tarefas(
    caminho: str | Path | None = None,
    pendentes: bool = False,
) -> list[dict[str, Any]]:
    """Lista as tarefas do app (herda o comportamento atual de `tarefas.listar`)."""
    return tarefas.listar(caminho, pendentes=pendentes)


def info_projeto() -> dict[str, Any]:
    """Dados estaticos e verificaveis sobre o projeto."""
    return {
        "nome": "agentes-lab",
        "versao": "0.1.0",
        "python_minimo": "3.12",
        "python_atual": f"{sys.version_info.major}.{sys.version_info.minor}",
        "modulos": ["contexto", "mcp", "ci", "local"],
        "comandos": [
            "make test",
            "make lint",
            "make demo-contexto",
            "make demo-mcp",
            "make demo-ci",
            "make demo-local",
        ],
        "bugs_intencionais": ["BUG-1", "BUG-2", "BUG-3"],
        "fonte_bugs": "docs/DEMO.md",
    }


def resumir_pytest(saida: str, codigo: int) -> dict[str, Any]:
    """Resume a saida textual do pytest em algo curto e serializavel."""
    linhas = [linha for linha in saida.strip().splitlines() if linha.strip()]
    ultima = linhas[-1] if linhas else ""
    return {
        "ok": codigo == 0,
        "codigo": codigo,
        "resumo": ultima[:300],
        "linhas_saida": len(linhas),
    }


def rodar_testes(timeout: int = 120) -> dict[str, Any]:
    """Roda `python -m pytest -q` na raiz do projeto, sem argumentos do chamador."""
    try:
        processo = subprocess.run(
            [sys.executable, "-m", "pytest", "-q"],
            cwd=RAIZ,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return {"ok": False, "codigo": -1, "resumo": f"timeout apos {timeout}s"}

    saida = (processo.stdout or "") + (processo.stderr or "")
    resultado = resumir_pytest(saida, processo.returncode)
    resultado["trecho"] = "\n".join(saida.strip().splitlines()[-8:])
    return resultado
