#!/usr/bin/env python3
"""Valida os workflows do GitHub Actions e imprime o roteiro manual da demo."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

RAIZ = Path(__file__).resolve().parents[1]
WORKFLOWS = RAIZ / ".github" / "workflows"
PADRAO_SEGREDO = re.compile(
    r"(?i)(api[_-]?key|token|secret|password)\s*[:=]\s*['\"][A-Za-z0-9_\-]{8,}['\"]"
)


def _gatilhos(dados: dict[str, Any]) -> list[str]:
    gatilho = dados.get("on") or dados.get(True)
    if isinstance(gatilho, str):
        return [gatilho]
    if isinstance(gatilho, list):
        return [str(item) for item in gatilho]
    if isinstance(gatilho, dict):
        return [str(chave) for chave in gatilho]
    return []


def validar_arquivo(caminho: Path) -> tuple[list[str], list[str]]:
    """Retorna (problemas, gatilhos) de um workflow."""
    problemas: list[str] = []
    texto = caminho.read_text(encoding="utf-8")
    try:
        dados = yaml.safe_load(texto)
    except yaml.YAMLError as exc:
        return [f"{caminho.name}: YAML invalido: {exc}"], []

    if not isinstance(dados, dict):
        return [f"{caminho.name}: raiz nao e um mapa YAML"], []
    if "jobs" not in dados or not isinstance(dados["jobs"], dict):
        problemas.append(f"{caminho.name}: falta o bloco jobs")
    if "on" not in dados and True not in dados:
        problemas.append(f"{caminho.name}: falta o bloco on")
    if not dados.get("permissions"):
        problemas.append(f"{caminho.name}: permissions ausente (use minimo privilegio)")
    if "pull_request_target" in _gatilhos(dados):
        problemas.append(f"{caminho.name}: pull_request_target e inseguro para esta demo")
    if PADRAO_SEGREDO.search(texto):
        problemas.append(f"{caminho.name}: possivel segredo literal no YAML")

    for job in (dados.get("jobs") or {}).values():
        for step in (job or {}).get("steps", []) or []:
            uses = step.get("uses")
            if not uses:
                continue
            if "opencode" in uses and "@" not in uses:
                problemas.append(f"{caminho.name}: action do opencode sem versao fixada")
            if uses.endswith("@latest") or uses.endswith("@main"):
                problemas.append(f"{caminho.name}: {uses} nao esta fixada")

    return problemas, _gatilhos(dados)


def validar_workflows() -> list[str]:
    problemas: list[str] = []
    arquivos = sorted(WORKFLOWS.glob("*.yml")) + sorted(WORKFLOWS.glob("*.yaml"))
    if not arquivos:
        return [".github/workflows nao contem workflows"]
    for caminho in arquivos:
        encontrados, gatilhos = validar_arquivo(caminho)
        problemas.extend(encontrados)
        estado = "ok" if not encontrados else f"{len(encontrados)} problema(s)"
        print(f"- {caminho.name}: {estado}; gatilhos: {', '.join(gatilhos) or '-'}")
    return problemas


def imprimir_roteiro() -> None:
    print(
        """
Roteiro manual da demo de CI/CD:
1. Crie um repositorio no GitHub e envie este projeto (git remote add origin ...).
2. Settings > Secrets and variables > Actions:
   - Secret OPENCODE_API_KEY (chave do provedor).
   - Variable OPENCODE_MODEL (ex.: provedor/modelo; obrigatoria nos workflows).
3. Habilite Actions em Settings > Actions > General.
4. Crie um branch: git switch -c demo/bug-2
5. Peca ao opencode para corrigir o BUG-2, rode make test e make lint.
6. git add -A && git commit -m "fix: filtro de pendentes"
7. git push -u origin demo/bug-2 && gh pr create --fill
8. Checks esperados: "CI / lint + pytest" verde e "opencode review" comentando.
9. Em uma issue/PR, comente "/oc resuma os riscos deste diff".
"""
    )


def main() -> int:
    problemas = validar_workflows()
    imprimir_roteiro()
    if problemas:
        print("Falhas encontradas:")
        for problema in problemas:
            print(f"  - {problema}")
        return 1
    print("Workflows validados sem problemas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
