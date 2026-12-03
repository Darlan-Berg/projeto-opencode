# Modulo 1 — economia de tokens e contexto

## Arquivos

- `AGENTS.md` (na raiz): instrucoes enxutas, carregadas em toda sessao.
- `AGENTS.exemplo-ruim.md`: anti-exemplo inchado, usado so na comparacao.
- `prompts/`: tres pares `ruim` vs `bom` para a mesma tarefa.
- `token_report.py`: mede tokens com `tiktoken` e imprime tabela/CSV.

## Rodar

```bash
make demo-contexto
.venv/bin/python contexto/token_report.py --csv
```

O script usa `cl100k_base` como proxy. Se `tiktoken` nao estiver instalado,
aplica a heuristica documentada de ~4 caracteres por token e avisa na saida.

## O que observar

1. `AGENTS.md` e carregado sempre: cada linha tem custo recorrente.
2. Prompt bom pode ser maior que o ruim, mas reduz retrabalho e saida inutil.
3. Referenciar um trecho com `@` custa muito menos que o arquivo inteiro.
4. Instrucoes devem ser verificaveis: comando, criterio de aceite e formato.

## Agentes

- `.opencode/agents/revisor.md`: `mode: all`, nega `edit`, `shell` e `subagent`.
- `.opencode/agents/pesquisador.md`: `mode: subagent`, somente leitura.

As permissoes usam o formato V2 (`permissions` como lista ordenada). A ultima
regra que casa vence; o padrao e `ask`.
