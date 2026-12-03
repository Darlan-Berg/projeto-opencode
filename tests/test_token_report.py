from __future__ import annotations

from contexto import token_report


def test_contar_tokens_retorna_positivo():
    assert token_report.contar_tokens("") >= 0
    assert token_report.contar_tokens("uma frase curta") > 1


def test_extrair_funcao_pega_apenas_o_trecho():
    trecho = token_report.extrair_funcao(token_report.ARQUIVO_APP, "concluir")

    assert "def concluir" in trecho
    assert "def listar" not in trecho
    assert "BUG-1" in trecho


def test_relatorio_tem_tres_pares():
    linhas = token_report.montar_linhas()
    comparacoes = {linha.item: linha.comparacao for linha in linhas}

    assert len(linhas) == 6
    assert comparacoes["AGENTS.md (bom)"].startswith("-")
    assert comparacoes["Trecho relevante"].startswith("-")
