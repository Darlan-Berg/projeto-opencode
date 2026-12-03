"""Armazenamento simples de tarefas em JSON.

Este modulo contem lacunas intencionais usadas nas demos. Veja docs/DEMO.md:
BUG-1 (indice 1-based no CLI vs 0-based aqui), BUG-2 (filtro de pendentes
invertido) e BUG-3 (falta de validacao de titulo).
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

DEFAULT_DB = Path(".tarefas.json")


def caminho_db(caminho: str | Path | None = None) -> Path:
    """Resolve o caminho do banco: argumento > AGENTES_LAB_DB > padrao."""
    if caminho:
        return Path(caminho)
    env = os.environ.get("AGENTES_LAB_DB")
    return Path(env) if env else DEFAULT_DB


def carregar(caminho: str | Path | None = None) -> list[dict[str, Any]]:
    """Le a lista de tarefas do disco."""
    destino = caminho_db(caminho)
    if not destino.exists():
        return []
    dados = json.loads(destino.read_text(encoding="utf-8"))
    if not isinstance(dados, list):
        raise ValueError(f"{destino} nao contem uma lista JSON")
    return dados


def salvar(tarefas: list[dict[str, Any]], caminho: str | Path | None = None) -> None:
    """Grava a lista de tarefas no disco."""
    destino = caminho_db(caminho)
    destino.write_text(
        json.dumps(tarefas, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def adicionar(titulo: str, caminho: str | Path | None = None) -> dict[str, Any]:
    """Adiciona uma tarefa.

    BUG-3: nao valida titulo vazio nem duplicado.
    """
    tarefas = carregar(caminho)
    tarefa = {"titulo": titulo, "feita": False}
    tarefas.append(tarefa)
    salvar(tarefas, caminho)
    return tarefa


def listar(
    caminho: str | Path | None = None,
    pendentes: bool = False,
) -> list[dict[str, Any]]:
    """Lista tarefas, opcionalmente apenas as pendentes.

    BUG-2: quando pendentes=True, o filtro devolve as concluidas.
    """
    tarefas = carregar(caminho)
    if pendentes:
        return [tarefa for tarefa in tarefas if tarefa["feita"]]
    return tarefas


def concluir(indice: int, caminho: str | Path | None = None) -> dict[str, Any]:
    """Marca uma tarefa como concluida.

    BUG-1: o CLI exibe indices a partir de 1, mas aqui o indice e 0-based.
    """
    tarefas = carregar(caminho)
    tarefa = tarefas[indice]
    tarefa["feita"] = True
    salvar(tarefas, caminho)
    return tarefa


def remover(indice: int, caminho: str | Path | None = None) -> dict[str, Any]:
    """Remove uma tarefa pelo indice informado (1-based, como no CLI)."""
    tarefas = carregar(caminho)
    tarefa = tarefas.pop(indice - 1)
    salvar(tarefas, caminho)
    return tarefa
