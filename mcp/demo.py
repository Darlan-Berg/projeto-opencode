#!/usr/bin/env python3
"""Demo do servidor MCP via client in-memory (sem abrir subprocesso/porta)."""

from __future__ import annotations

import asyncio

from server import mcp

from mcp import Client


def _texto(resultado: object) -> str:
    estruturado = getattr(resultado, "structured_content", None)
    if estruturado is not None:
        return repr(estruturado)
    conteudo = getattr(resultado, "content", None) or []
    partes = [getattr(item, "text", "") for item in conteudo]
    return " ".join(parte for parte in partes if parte).strip() or repr(resultado)


async def main() -> None:
    async with Client(mcp, raise_exceptions=True) as cliente:
        ferramentas = await cliente.list_tools()
        print("Ferramentas expostas pelo MCP agentes-lab:")
        for ferramenta in ferramentas.tools:
            descricao = (ferramenta.description or "").splitlines()[0]
            print(f"  - {ferramenta.name}: {descricao}")

        print("\nChamando info_projeto...")
        info = await cliente.call_tool("info_projeto", {})
        print(_texto(info))

        print("\nChamando listar_tarefas...")
        tarefas = await cliente.call_tool("listar_tarefas", {})
        print(_texto(tarefas))

        print("\nChamando rodar_testes (pode levar alguns segundos)...")
        testes = await cliente.call_tool("rodar_testes", {})
        print(_texto(testes))


if __name__ == "__main__":
    asyncio.run(main())
