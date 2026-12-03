# Roteiro da demo ao vivo

Duracao alvo: 20–25 min. Todos os comandos partem da raiz do projeto.

## Preparacao (antes da apresentacao)

```bash
make setup
make test
make lint
make demo-contexto
```

Deixe o opencode aberto no diretorio do projeto e um terminal visivel para os
comandos `make`.

## Lacunas intencionais do app

| ID | Onde | Comportamento atual | Esperado |
|---|---|---|---|
| BUG-1 | `tarefas.concluir()` | trata o indice 1-based do CLI como 0-based | marcar a tarefa exibida |
| BUG-2 | `tarefas.listar(pendentes=True)` | devolve concluidas | devolver pendentes |
| BUG-3 | `tarefas.adicionar()` | aceita titulo vazio/duplicado | levantar `ValueError` |

Os testes `xfail` em `tests/test_tarefas.py` documentam os tres casos. Nao os
remova: eles mostram que o problema e conhecido e delimitado.

---

# Modulo 1 — economia de tokens e engenharia de contexto

## 1. Medir o custo do contexto (2 min)

```bash
make demo-contexto
```

Saida real nesta maquina (tiktoken `cl100k_base`, dez/2026):

```text
Item               Tokens  Caracteres   vs. par
----------------  -------  ----------  --------
AGENTS.md (ruim)     2594        8821         -
AGENTS.md (bom)       572        1796      -78%
Prompt 01 (ruim)       37         133         -
Prompt 01 (bom)       215         657     +481%
Arquivo inteiro       763        2639         -
Trecho relevante      106         338      -86%
```

Fale: o `AGENTS.md` bom custa 78% menos tokens e carrega em **toda** interacao.
O prompt bom e maior, porem fecha escopo, arquivos e criterio de aceite; ele
evita idas e voltas, que custam muito mais do que 178 tokens.

Para gerar o CSV em `contexto/token_report.csv`:

```bash
.venv/bin/python contexto/token_report.py --csv
```

## 2. `/init` e AGENTS.md (2 min)

No opencode, rode `/init` em uma copia descartavel se quiser mostrar o que ele
gera. Depois compare com o `AGENTS.md` deste repo: comandos, convencoes, o que
nao fazer e os bugs conhecidos. Regra pratica: cada linha precisa evitar um erro
real; o resto e ruido.

## 3. Plan vs. build (3 min)

1. Pressione **Shift+Tab** (ou use `/agents`) e escolha `plan`.
2. Peca: "Planeje a correcao do BUG-2 sem editar arquivos. Liste arquivos,
   teste e criterio de aceite."
3. Mostre que o plano nao altera o repo.
4. Troque para `build` e peca a correcao usando o prompt bom
   `contexto/prompts/01-escopo-bom.md`.

## 4. Subagentes (2 min)

Peca no `build`:

```text
Use o subagente pesquisador para localizar onde o filtro de pendentes e
aplicado. Quero um resumo de no maximo 5 linhas com arquivo e linha.
```

Mostre que o subagente tem contexto novo, nao edita e devolve um resumo curto.
Se quiser comparar, pergunte a mesma coisa sem subagente e observe o contexto
crescer.

## 5. Compactacao (2 min)

Explore arquivos por alguns turnos e rode `/compact`. Explique: a compactacao
resume o historico, mas nao substitui um `AGENTS.md` enxuto nem prompts com
escopo. Contexto e orcamento, nao armazenamento infinito.

## 6. Observar tokens e custo (1 min)

- Na TUI V2, acompanhe o painel/rodape de contexto (tokens, % da janela, custo).
- No terminal: `opencode stats --cost`.
- Compare antes e depois de `/compact`.

## 7. Fechamento do modulo (1 min)

- `AGENTS.md` enxuto, `instructions` minimo, prompts com `@`, criterio de aceite
  e formato de saida.
- Agentes `revisor` (somente leitura) e `pesquisador` (subagente) reduzem
  superficie de acao e contexto.
- Nao coloque segredos nem tutoriais gigantes no contexto permanente.

<!-- MODULOS 2, 3 e 4 serao adicionados nas proximas etapas. -->
