from __future__ import annotations

from local import benchmark


def test_validadores_das_tarefas():
    tarefas = {tarefa.nome: tarefa for tarefa in benchmark.tarefas_padrao()}

    assert tarefas["soma"].validador("42")
    assert tarefas["pares"].validador("2, 4, 6")
    assert tarefas["concordancia"].validador("Os testes passam")
    assert tarefas["capital"].validador("Brasília")
    assert tarefas["formato"].validador("OK.")
    assert not tarefas["soma"].validador("41")


def test_estimar_tokens():
    assert benchmark.estimar_tokens("") == 0
    assert benchmark.estimar_tokens("abcd") == 1
    assert benchmark.estimar_tokens("a" * 40) == 10


def test_executar_calcula_tokens_por_segundo(monkeypatch):
    monkeypatch.setattr(
        benchmark,
        "chamar_openai",
        lambda *args, **kwargs: ("42", {"completion_tokens": 2}, 0.5),
    )
    tarefa = benchmark.Tarefa("soma", "quanto e 17+25?", lambda texto: texto == "42")

    resultados = benchmark.executar("local", "http://x", "", "modelo", [tarefa])

    assert resultados[0].ok is True
    assert resultados[0].tokens == 2
    assert resultados[0].tokens_por_s == 4.0
    assert benchmark.resumir(resultados)[0].startswith("local: 1/1 ok")


def test_executar_registra_erro_e_para(monkeypatch):
    def falhar(*args, **kwargs):
        raise OSError("sem servidor")

    monkeypatch.setattr(benchmark, "chamar_openai", falhar)
    tarefas = benchmark.tarefas_padrao()

    resultados = benchmark.executar("local", "http://x", "", "modelo", tarefas)

    assert len(resultados) == 1
    assert resultados[0].erro == "sem servidor"
