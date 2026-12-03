from __future__ import annotations

import pytest

from agentes_lab import tarefas


def test_adicionar_e_listar(tmp_path):
    db = tmp_path / "tarefas.json"
    tarefas.adicionar("estudar contexto", db)
    tarefas.adicionar("configurar MCP", db)

    itens = tarefas.listar(db)

    assert [t["titulo"] for t in itens] == ["estudar contexto", "configurar MCP"]
    assert itens[0]["feita"] is False


def test_salvar_e_carregar_preservam_dados(tmp_path):
    db = tmp_path / "tarefas.json"
    tarefas.salvar([{"titulo": "demo", "feita": True}], db)

    assert tarefas.carregar(db) == [{"titulo": "demo", "feita": True}]


def test_remover_usa_indice_um_based(tmp_path):
    db = tmp_path / "tarefas.json"
    tarefas.adicionar("primeira", db)
    tarefas.adicionar("segunda", db)

    removida = tarefas.remover(1, db)

    assert removida["titulo"] == "primeira"
    assert [t["titulo"] for t in tarefas.listar(db)] == ["segunda"]


@pytest.mark.xfail(reason="BUG-1: concluir trata indice do CLI como 0-based", strict=False)
def test_concluir_usa_indice_um_based(tmp_path):
    db = tmp_path / "tarefas.json"
    tarefas.adicionar("primeira", db)
    tarefas.adicionar("segunda", db)

    tarefas.concluir(1, db)

    assert tarefas.listar(db)[0]["feita"] is True


@pytest.mark.xfail(reason="BUG-2: filtro de pendentes devolve concluidas", strict=False)
def test_listar_pendentes_exclui_concluidas(tmp_path):
    db = tmp_path / "tarefas.json"
    tarefas.adicionar("pendente", db)
    tarefas.adicionar("concluida", db)
    tarefas.salvar(
        [
            {"titulo": "pendente", "feita": False},
            {"titulo": "concluida", "feita": True},
        ],
        db,
    )

    assert [t["titulo"] for t in tarefas.listar(db, pendentes=True)] == ["pendente"]


@pytest.mark.xfail(reason="BUG-3: titulo vazio e aceito", strict=False)
def test_adicionar_rejeita_titulo_vazio(tmp_path):
    with pytest.raises(ValueError):
        tarefas.adicionar("   ", tmp_path / "tarefas.json")


def test_cli_lista_saida(tmp_path, capsys):
    from agentes_lab import cli

    db = tmp_path / "tarefas.json"
    assert cli.main(["--db", str(db), "add", "tarefa cli"]) == 0
    assert cli.main(["--db", str(db), "list"]) == 0

    saida = capsys.readouterr().out
    assert "1. tarefa cli" in saida
