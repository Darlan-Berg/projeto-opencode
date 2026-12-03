from __future__ import annotations

from types import SimpleNamespace

from agentes_lab import mcp_tools, tarefas


def test_listar_tarefas_usa_mesmo_armazenamento(tmp_path):
    db = tmp_path / "tarefas.json"
    tarefas.adicionar("via mcp", db)

    assert mcp_tools.listar_tarefas(db)[0]["titulo"] == "via mcp"


def test_info_projeto_tem_campos_estaveis():
    info = mcp_tools.info_projeto()

    assert info["nome"] == "agentes-lab"
    assert "make test" in info["comandos"]
    assert info["bugs_intencionais"] == ["BUG-1", "BUG-2", "BUG-3"]


def test_resumir_pytest_verde():
    resumo = mcp_tools.resumir_pytest("...\n7 passed, 3 xfailed in 0.15s\n", 0)

    assert resumo == {
        "ok": True,
        "codigo": 0,
        "resumo": "7 passed, 3 xfailed in 0.15s",
        "linhas_saida": 2,
    }


def test_rodar_testes_com_subprocesso_simulado(monkeypatch):
    falso = SimpleNamespace(stdout="1 passed in 0.01s\n", stderr="", returncode=0)
    monkeypatch.setattr(mcp_tools.subprocess, "run", lambda *args, **kwargs: falso)

    resultado = mcp_tools.rodar_testes()

    assert resultado["ok"] is True
    assert resultado["resumo"] == "1 passed in 0.01s"
    assert "trecho" in resultado
