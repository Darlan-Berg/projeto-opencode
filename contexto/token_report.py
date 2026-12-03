#!/usr/bin/env python3
"""Compara o custo de contexto de arquivos bons e ruins.

Usa `tiktoken` (encoding cl100k_base) quando disponivel. Se a biblioteca nao
estiver instalada, cai em uma estimativa documentada de ~4 caracteres/token.
Os numeros sao uma proxy: o tokenizer real varia por modelo.
"""

from __future__ import annotations

import argparse
import ast
import csv
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ARQUIVO_APP = RAIZ / "src" / "agentes_lab" / "tarefas.py"


@dataclass(frozen=True)
class Linha:
    item: str
    tokens: int
    caracteres: int
    comparacao: str


@lru_cache(maxsize=1)
def obter_encoding() -> tuple[object | None, str]:
    """Retorna (encoding, nome) ou (None, heuristica) se tiktoken faltar."""
    try:
        import tiktoken
    except ImportError:
        return None, "heuristica ~4 caracteres/token"
    return tiktoken.get_encoding("cl100k_base"), "tiktoken cl100k_base"


def contar_tokens(texto: str) -> int:
    """Conta tokens do texto; usa heuristica se tiktoken nao estiver disponivel."""
    encoding, _ = obter_encoding()
    if encoding is None:
        return max(1, (len(texto) + 3) // 4)
    return len(encoding.encode(texto))


def ler(relativo: str | Path) -> str:
    return (RAIZ / relativo).read_text(encoding="utf-8")


def extrair_funcao(caminho: Path, nome: str) -> str:
    """Extrai o codigo-fonte de uma funcao usando AST."""
    texto = caminho.read_text(encoding="utf-8")
    arvore = ast.parse(texto)
    for no in ast.walk(arvore):
        if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef)) and no.name == nome:
            trecho = ast.get_source_segment(texto, no)
            if trecho:
                return trecho
    raise ValueError(f"funcao {nome!r} nao encontrada em {caminho}")


def _economia(base: int, otimizado: int) -> str:
    if base == 0:
        return "-"
    variacao = (otimizado - base) / base * 100
    return f"{variacao:+.0f}%"


def _par(base: tuple[str, str], otimizado: tuple[str, str]) -> list[Linha]:
    (rotulo_base, texto_base), (rotulo_otimizado, texto_otimizado) = base, otimizado
    tokens_base = contar_tokens(texto_base)
    tokens_otimizado = contar_tokens(texto_otimizado)
    return [
        Linha(rotulo_base, tokens_base, len(texto_base), "-"),
        Linha(
            rotulo_otimizado,
            tokens_otimizado,
            len(texto_otimizado),
            _economia(tokens_base, tokens_otimizado),
        ),
    ]


def montar_linhas() -> list[Linha]:
    """Monta as linhas dos tres pares comparados."""
    linhas: list[Linha] = []
    linhas += _par(
        ("AGENTS.md (ruim)", ler("contexto/AGENTS.exemplo-ruim.md")),
        ("AGENTS.md (bom)", ler("AGENTS.md")),
    )
    linhas += _par(
        ("Prompt 01 (ruim)", ler("contexto/prompts/01-escopo-ruim.md")),
        ("Prompt 01 (bom)", ler("contexto/prompts/01-escopo-bom.md")),
    )
    linhas += _par(
        ("Arquivo inteiro", ler("src/agentes_lab/tarefas.py")),
        ("Trecho relevante", extrair_funcao(ARQUIVO_APP, "concluir")),
    )
    return linhas


def imprimir_tabela(linhas: list[Linha]) -> None:
    _, nome_encoding = obter_encoding()
    largura = max(len(linha.item) for linha in linhas)
    print(f"Tokenizer: {nome_encoding}")
    print()
    print(f"{'Item':<{largura}}  {'Tokens':>7}  {'Caracteres':>10}  {'vs. par':>8}")
    print(f"{'-' * largura}  {'-' * 7}  {'-' * 10}  {'-' * 8}")
    for linha in linhas:
        print(
            f"{linha.item:<{largura}}  {linha.tokens:>7}  "
            f"{linha.caracteres:>10}  {linha.comparacao:>8}"
        )
    print()
    print("Nota: cl100k_base e uma proxy; o tokenizer real varia por modelo.")


def salvar_csv(linhas: list[Linha], destino: Path) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    with destino.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo)
        escritor.writerow(["item", "tokens", "caracteres", "vs_par"])
        for linha in linhas:
            escritor.writerow([linha.item, linha.tokens, linha.caracteres, linha.comparacao])
    print(f"CSV gravado em {destino}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Relatorio de tokens do agentes-lab")
    parser.add_argument(
        "--csv",
        nargs="?",
        const=str(RAIZ / "contexto" / "token_report.csv"),
        help="grava CSV (padrao: contexto/token_report.csv)",
    )
    args = parser.parse_args(argv)

    linhas = montar_linhas()
    imprimir_tabela(linhas)
    if args.csv:
        salvar_csv(linhas, Path(args.csv))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
