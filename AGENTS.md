# AGENTS.md — agentes-lab

## Objetivo
Demo de programacao com agentes (opencode): contexto, MCP, CI/CD e modelos locais.
O app em `src/agentes_lab/` e uma CLI de tarefas com 3 lacunas intencionais.

## Comandos
- `make setup` — cria `.venv` e instala dependencias.
- `make test` — pytest (deve ficar verde; bugs conhecidos sao `xfail`).
- `make lint` — `ruff check` + `ruff format --check`.
- `make demo-contexto|demo-mcp|demo-ci|demo-local` — demos por modulo.

## Estrutura
- `src/agentes_lab/` — app e logica reutilizada pelas ferramentas MCP.
- `tests/` — testes; nao remova os `xfail`, eles documentam BUG-1..3.
- `contexto/`, `mcp/`, `local/`, `.github/workflows/` — modulos da demo.
- `docs/DEMO.md` — roteiro ao vivo; `docs/SLIDES.md` — slides.

## Convencoes
- Python 3.12+, tipagem com `from __future__ import annotations`.
- Texto para pessoas em portugues do Brasil; codigo e nomes em ASCII.
- Linha maxima 100; imports ordenados pelo ruff.
- Toda ferramenta MCP deve ser testavel sem abrir subprocesso de rede.
- Mudou comportamento? Atualize os testes e `docs/DEMO.md` no mesmo commit.

## O que NAO fazer
- Nunca commitar `.env`, chaves, tokens ou dados pessoais.
- Nao executar `git push`, `git push --force`, `rm -rf` ou `curl | sh` sem pedido explicito.
- Nao instalar dependencias que exijam GPU obrigatoria.
- Nao "corrigir" BUG-1..3 fora do roteiro da demo sem atualizar a documentacao.
- Nao adicionar instrucoes longas aqui: cada linha precisa evitar um erro real.
- Nao editar arquivos fora do escopo pedido; prefira `plan` antes de mudancas grandes.

## Bugs intencionais
- BUG-1: `tarefas.concluir()` trata indice 1-based do CLI como 0-based.
- BUG-2: `tarefas.listar(pendentes=True)` devolve concluidas.
- BUG-3: `tarefas.adicionar()` aceita titulo vazio e duplicado.
