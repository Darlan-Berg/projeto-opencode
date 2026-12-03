from __future__ import annotations

from tools import validar_workflows


def test_workflows_sem_problemas():
    assert validar_workflows.validar_workflows() == []


def test_ci_declara_cache_e_permissao_minima():
    problemas, gatilhos = validar_workflows.validar_arquivo(validar_workflows.WORKFLOWS / "ci.yml")
    texto = (validar_workflows.WORKFLOWS / "ci.yml").read_text(encoding="utf-8")

    assert problemas == []
    assert "pull_request" in gatilhos
    assert "cache: pip" in texto
    assert "contents: read" in texto
