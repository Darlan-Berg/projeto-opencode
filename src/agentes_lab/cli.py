"""CLI de tarefas do agentes-lab."""

from __future__ import annotations

import argparse
import sys

from agentes_lab import tarefas


def _criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tarefas", description="Lista de tarefas simples")
    parser.add_argument("--db", help="caminho do arquivo JSON (padrao: .tarefas.json)")
    sub = parser.add_subparsers(dest="comando", required=True)

    add = sub.add_parser("add", help="adiciona uma tarefa")
    add.add_argument("titulo")

    listar = sub.add_parser("list", help="lista tarefas")
    listar.add_argument("--pendentes", action="store_true", help="mostra apenas pendentes")

    done = sub.add_parser("done", help="conclui uma tarefa pelo numero exibido")
    done.add_argument("indice", type=int)

    rm = sub.add_parser("rm", help="remove uma tarefa pelo numero exibido")
    rm.add_argument("indice", type=int)

    return parser


def _imprimir(itens: list[dict]) -> None:
    if not itens:
        print("(nenhuma tarefa)")
        return
    for numero, tarefa in enumerate(itens, start=1):
        marca = "x" if tarefa["feita"] else " "
        print(f"[{marca}] {numero}. {tarefa['titulo']}")


def main(argv: list[str] | None = None) -> int:
    args = _criar_parser().parse_args(argv)
    try:
        if args.comando == "add":
            tarefa = tarefas.adicionar(args.titulo, args.db)
            print(f"Adicionada: {tarefa['titulo']}")
        elif args.comando == "list":
            _imprimir(tarefas.listar(args.db, pendentes=args.pendentes))
        elif args.comando == "done":
            tarefa = tarefas.concluir(args.indice, args.db)
            print(f"Concluida: {tarefa['titulo']}")
        elif args.comando == "rm":
            tarefa = tarefas.remover(args.indice, args.db)
            print(f"Removida: {tarefa['titulo']}")
    except (IndexError, ValueError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
