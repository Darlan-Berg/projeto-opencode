#!/usr/bin/env python3
"""Benchmark pequeno: Ollama local vs. endpoint em nuvem compativel com OpenAI.

Sem GPU obrigatoria e sem dependencia do SDK da OpenAI. Se o Ollama nao estiver
rodando, imprime instrucoes e encerra com sucesso (nada e inventado).
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import time
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from urllib import error, request

RAIZ = Path(__file__).resolve().parents[1]
LOCAL_PADRAO = "http://localhost:11434/v1"
MODELO_LOCAL_PADRAO = "gemma4:12b"


@dataclass(frozen=True)
class Tarefa:
    nome: str
    prompt: str
    validador: Callable[[str], bool]


@dataclass
class Resultado:
    modelo: str
    tarefa: str
    ok: bool
    latencia_s: float
    tokens: int
    tokens_por_s: float
    erro: str = ""


def _normalizar(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto)
    ascii_texto = sem_acento.encode("ascii", "ignore").decode("ascii")
    return " ".join(ascii_texto.lower().split())


def tarefas_padrao() -> list[Tarefa]:
    return [
        Tarefa(
            "soma",
            "Quanto e 17 + 25? Responda apenas o numero.",
            lambda t: "42" in _normalizar(t),
        ),
        Tarefa(
            "pares",
            "Liste os numeros pares de 1 a 6, separados por virgula, sem texto extra.",
            lambda t: _normalizar(t).replace(" ", "") == "2,4,6",
        ),
        Tarefa(
            "concordancia",
            "Corrija a concordancia e responda apenas a frase: 'os teste passa'",
            lambda t: "testes passam" in _normalizar(t),
        ),
        Tarefa(
            "capital",
            "Qual e a capital do Brasil? Responda apenas o nome.",
            lambda t: _normalizar(t).strip(" .!") == "brasilia",
        ),
        Tarefa(
            "formato",
            "Responda apenas com a palavra OK em maiusculas.",
            lambda t: _normalizar(t).strip(" .!") == "ok",
        ),
    ]


def estimar_tokens(texto: str) -> int:
    """Estimativa documentada de ~4 caracteres/token."""
    if not texto:
        return 0
    return max(1, (len(texto) + 3) // 4)


def servidor_disponivel(base_url: str, timeout: float = 3.0) -> bool:
    """Faz GET /models para saber se o endpoint responde."""
    try:
        with request.urlopen(base_url.rstrip("/") + "/models", timeout=timeout):
            return True
    except (error.URLError, TimeoutError, OSError):
        return False


def chamar_openai(
    base_url: str,
    api_key: str,
    modelo: str,
    prompt: str,
    timeout: float = 120.0,
) -> tuple[str, dict, float]:
    """Chama /chat/completions e devolve (texto, usage, latencia)."""
    corpo = json.dumps(
        {
            "model": modelo,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0,
            "max_tokens": 64,
        }
    ).encode("utf-8")
    cabecalhos = {"Content-Type": "application/json"}
    if api_key:
        cabecalhos["Authorization"] = f"Bearer {api_key}"
    requisicao = request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=corpo,
        headers=cabecalhos,
        method="POST",
    )
    inicio = time.perf_counter()
    with request.urlopen(requisicao, timeout=timeout) as resposta:
        dados = json.loads(resposta.read().decode("utf-8"))
    latencia = time.perf_counter() - inicio
    escolha = (dados.get("choices") or [{}])[0]
    texto = (escolha.get("message") or {}).get("content") or ""
    return texto, dados.get("usage") or {}, latencia


def executar(
    rotulo: str,
    base_url: str,
    api_key: str,
    modelo: str,
    tarefas: list[Tarefa],
) -> list[Resultado]:
    resultados: list[Resultado] = []
    for tarefa in tarefas:
        try:
            texto, usage, latencia = chamar_openai(base_url, api_key, modelo, tarefa.prompt)
        except (error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
            resultados.append(
                Resultado(rotulo, tarefa.nome, False, 0.0, 0, 0.0, erro=str(exc)[:120])
            )
            break
        tokens = int(usage.get("completion_tokens") or estimar_tokens(texto))
        tokens_por_s = tokens / latencia if latencia > 0 else 0.0
        resultados.append(
            Resultado(
                rotulo,
                tarefa.nome,
                tarefa.validador(texto),
                latencia,
                tokens,
                tokens_por_s,
            )
        )
    return resultados


def imprimir_tabela(resultados: list[Resultado]) -> None:
    print(f"{'Modelo':<18} {'Tarefa':<14} {'OK':<4} {'Lat(s)':>7} {'Tokens':>7} {'Tok/s':>8}")
    print(f"{'-' * 18} {'-' * 14} {'-' * 4} {'-' * 7} {'-' * 7} {'-' * 8}")
    for resultado in resultados:
        if resultado.erro:
            print(
                f"{resultado.modelo:<18} {resultado.tarefa:<14} {'erro':<4} "
                f"{'-':>7} {'-':>7} {'-':>8}"
            )
            print(f"  erro: {resultado.erro}")
            continue
        marca = "sim" if resultado.ok else "nao"
        print(
            f"{resultado.modelo:<18} {resultado.tarefa:<14} {marca:<4} "
            f"{resultado.latencia_s:>7.2f} {resultado.tokens:>7} "
            f"{resultado.tokens_por_s:>8.1f}"
        )


def resumir(resultados: list[Resultado]) -> list[str]:
    linhas: list[str] = []
    modelos = sorted({resultado.modelo for resultado in resultados})
    for modelo in modelos:
        itens = [resultado for resultado in resultados if resultado.modelo == modelo]
        validos = [item for item in itens if not item.erro]
        aprovados = sum(1 for item in validos if item.ok)
        latencia = sum(item.latencia_s for item in validos) / len(validos) if validos else 0
        tokens = sum(item.tokens for item in validos)
        tok_s = sum(item.tokens_por_s for item in validos) / len(validos) if validos else 0
        linhas.append(
            f"{modelo}: {aprovados}/{len(itens)} ok | "
            f"latencia media {latencia:.2f}s | {tok_s:.1f} tok/s | {tokens} tokens"
        )
    return linhas


def salvar_csv(resultados: list[Resultado], destino: Path) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    with destino.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo)
        escritor.writerow(
            ["modelo", "tarefa", "ok", "latencia_s", "tokens", "tokens_por_s", "erro"]
        )
        for item in resultados:
            escritor.writerow(
                [
                    item.modelo,
                    item.tarefa,
                    item.ok,
                    f"{item.latencia_s:.3f}",
                    item.tokens,
                    f"{item.tokens_por_s:.2f}",
                    item.erro,
                ]
            )
    print(f"CSV gravado em {destino}")


def _instrucoes_local(base_url: str) -> None:
    print(f"Ollama nao respondeu em {base_url}.")
    print("Instale e prepare o modelo (Linux):")
    print("  curl -fsSL https://ollama.com/install.sh | sh")
    print("  ollama pull gemma4:12b")
    print("  ollama list && ollama show gemma4:12b")
    print("  OLLAMA_CONTEXT_LENGTH=65536 ollama serve")
    print("Depois rode: make demo-local")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Benchmark local vs nuvem")
    parser.add_argument(
        "--csv",
        nargs="?",
        const=str(RAIZ / "local" / "benchmark.csv"),
        help="grava CSV (padrao: local/benchmark.csv)",
    )
    args = parser.parse_args(argv)

    base_local = os.environ.get("OLLAMA_BASE_URL", LOCAL_PADRAO)
    modelo_local = os.environ.get("OLLAMA_MODEL", MODELO_LOCAL_PADRAO)
    base_nuvem = os.environ.get("CLOUD_BASE_URL", "").strip()
    modelo_nuvem = os.environ.get("CLOUD_MODEL", "").strip()
    chave_nuvem = os.environ.get("CLOUD_API_KEY", "").strip()

    tarefas = tarefas_padrao()
    resultados: list[Resultado] = []

    if servidor_disponivel(base_local):
        print(f"Executando {len(tarefas)} tarefas no Ollama ({modelo_local})...")
        resultados += executar("local", base_local, "", modelo_local, tarefas)
    else:
        _instrucoes_local(base_local)

    if base_nuvem and modelo_nuvem:
        print(f"Executando {len(tarefas)} tarefas na nuvem ({modelo_nuvem})...")
        resultados += executar("nuvem", base_nuvem, chave_nuvem, modelo_nuvem, tarefas)
    elif base_nuvem or modelo_nuvem:
        print("Nuvem ignorada: defina CLOUD_BASE_URL e CLOUD_MODEL juntos.")
    else:
        print("Nuvem desativada: defina CLOUD_BASE_URL, CLOUD_MODEL e CLOUD_API_KEY.")

    if not resultados:
        print("Nada executado. Preencha os slides com [PREENCHER apos rodar make demo-local].")
        return 0

    print()
    imprimir_tabela(resultados)
    print()
    print("Resumo:")
    for linha in resumir(resultados):
        print(f"  {linha}")
    if args.csv:
        salvar_csv(resultados, Path(args.csv))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
