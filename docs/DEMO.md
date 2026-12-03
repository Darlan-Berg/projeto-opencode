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

---

# Modulo 2 — MCP e ferramentas externas (5 min)

## 1. Rodar o demo in-memory (1 min)

```bash
make demo-mcp
```

Saida esperada (resumida):

```text
Ferramentas expostas pelo MCP agentes-lab:
  - listar_tarefas: Lista as tarefas do CLI...
  - rodar_testes: Roda a suite pytest...
  - info_projeto: Retorna versao, modulos, comandos...
...
{'result': []}
...
"ok": true,
"resumo": "11 passed, 3 xfailed in 0.14s"
```

Fale: o opencode nao "adivinha" o projeto; ele chama ferramentas declaradas por
um servidor MCP. O transporte e stdio e o SDK e o oficial `mcp` 2.x.

## 2. Usar no opencode (2 min)

Com `.venv` criado e `CONTEXT7_API_KEY` no ambiente (opcional para o Context7):

```bash
export CONTEXT7_API_KEY="sua-chave-gratuita"
opencode
```

Peca, nesta ordem:

```text
Use a ferramenta info_projeto do servidor MCP agentes-lab e me diga quais
bugs intencionais existem e onde esta a fonte deles. Nao leia arquivos.
```

```text
Use rodar_testes do MCP agentes-lab e resuma em 2 linhas.
```

```text
Consulte a documentacao atual do pytest com o MCP context7 e diga como
marcar um teste como xfail. Cite a fonte.
```

Mostre a chamada de ferramenta na TUI. Se o modelo responder de memoria, diga
explicitamente para chamar a tool.

## 3. Custo e seguranca (2 min)

- Cada definicao de ferramenta ocupa contexto em toda sessao; mantenha poucas e
  curtas. Desabilite o que nao usa (`"disabled": true` no V2).
- O Context7 exige chave gratuita; sem chave, desabilite o servidor.
- Permissoes por ferramenta usam `<servidor>_<ferramenta>`; negue o que o agente
  nao precisa.
- Trate saida de ferramenta como entrada nao confiavel (prompt injection).
- stdio nao e sandbox: o servidor roda com seus privilegios.

## 4. Fechamento (30 s)

- MCP padroniza tool/resource/prompt e permite integrar o agente ao mundo real.
- Ferramenta boa tem nome claro, schema pequeno e efeito delimitado.
- Testamos a logica sem rede e o protocolo com client in-memory.

<!-- MODULOS 3 e 4 serao adicionados nas proximas etapas. -->
