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

---

# Modulo 3 — CI/CD com GitHub Actions (5 min)

## 1. CI classico local (1 min)

```bash
make demo-ci
```

Saida esperada:

```text
- ci.yml: ok; gatilhos: push, pull_request
- opencode-review.yml: ok; gatilhos: pull_request
- opencode.yml: ok; gatilhos: issue_comment, pull_request_review_comment
...
Workflows validados sem problemas.
```

O `ci.yml` roda em `push` para `main` e em todo `pull_request`: instala Python
3.12 com cache de pip (`pyproject.toml`), roda `ruff check`,
`ruff format --check` e `pytest -q`. Permissao unica: `contents: read`.

## 2. Passos manuais (antes da demo)

1. Crie o repositorio no GitHub e envie o projeto:
   `git remote add origin git@github.com:SEU_USUARIO/agentes-lab.git` e
   `git push -u origin main`.
2. Em **Settings > Secrets and variables > Actions**, crie o secret
   `OPENCODE_API_KEY` e a variable `OPENCODE_MODEL` (formato
   `provedor/modelo`; os workflows nao tem default).
3. Em **Settings > Actions > General**, permita workflows.
4. (Opcional) Instale o app oficial legado em
   <https://github.com/apps/opencode-agent>; o modo usado aqui e
   `use_github_token: true`, que dispensa o app.

> **Importante (dez/2026):** a action oficial do GitHub foi descontinuada em
> 25/10/2026. Os workflows usam a ultima tag oficial `github-v1.2.28`
> (`anomalyco/opencode/github`). Trate como legado: o CI classico continua
> valendo e e a parte garantida da demo. Se a action parar de funcionar, o
> workflow falha de forma isolada, sem derrubar `ci.yml`.

## 3. Abrir o PR de demonstracao (2 min)

```bash
git switch -c demo/bug-2
```

No opencode, use o prompt bom `contexto/prompts/01-escopo-bom.md` para corrigir o
BUG-2. Depois:

```bash
make test
make lint
git add -A
git commit -m "fix: filtro de pendentes"
git push -u origin demo/bug-2
gh pr create --fill --title "Corrige filtro de tarefas pendentes"
```

Se nao tiver `gh`, abra o PR pela interface do GitHub.

O que observar:

- Check **CI / lint + pytest**: verde (ou vermelho se o agente quebrar algo).
- Check **opencode review**: um comentario do agente `revisor`, somente leitura,
  com bugs/testes/seguranca. O arquivo de compatibilidade
  `.opencode/agent/revisor.md` existe porque a action legada procura o diretorio
  no singular; a definicao V2 fica em `.opencode/agents/revisor.md`.
- O job e pulado em PR de fork (protecao de segredos) e em draft.

## 4. Comando `/oc` (1 min)

Comente em uma issue ou PR (como owner/member/collaborator):

```text
/oc resuma os riscos deste diff e sugira um teste que falta
```

O workflow `opencode.yml` so dispara para `/oc` ou `/opencode` de pessoas com
`author_association` OWNER, MEMBER ou COLLABORATOR, e responde usando o token do
GitHub. Permissoes minimas: `contents: read`, `pull-requests: read`,
`issues: write`.

## 5. Seguranca (1 min)

- Segredos so em `secrets`/`vars`; nunca no YAML.
- Nao use `pull_request_target` com checkout do codigo do fork.
- Fixe actions por versao/tag; `@latest` e `@main` sao bloqueados pelo validador.
- Permissoes minimas por workflow; o validador exige bloco `permissions`.
- Comentarios sao entrada nao confiavel: restrinja quem pode disparar e revise o
  que o agente pode escrever.

---

# Modulo 4 — modelos locais com Ollama e Gemma 4 (5 min)

## 1. Instalar e confirmar a tag (1 min)

```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama pull gemma4:12b
ollama list
ollama show gemma4:12b
```

Fale: `gemma4` existe, mas as tags reais sao `e2b`, `e4b`, `12b`, `26b`, `31b`.
**Nao existe `gemma4:4b` nem `gemma4:27b`**. Confirme sempre com `ollama list`;
tags mudam. `12b` pesa ~8 GB e e o recomendado para a demo; `e4b` e a opcao mais
leve para CPU.

## 2. Contexto (`num_ctx`) (1 min)

O endpoint OpenAI do Ollama **nao** aceita `num_ctx` por requisicao. Suba o
servidor com contexto maior ou crie uma variante:

```bash
OLLAMA_CONTEXT_LENGTH=65536 ollama serve
# ou
ollama create gemma4-64k -f local/Modelfile.example
```

Explique: o padrao e pequeno para agentes (a FAQ oficial cita 4096; a doc de
context length varia com a VRAM). O `limit.context` do `opencode.json` e
metadado, nao altera o `num_ctx` real.

## 3. Selecionar no opencode (30 s)

No opencode, abra `/models` e escolha `ollama/gemma4:12b` (ou
`ollama/gemma4-64k`). O provider ja esta em `opencode.json` com
`settings.baseURL = http://localhost:11434/v1`.

## 4. Rodar o benchmark (2 min)

```bash
make demo-local
```

Se o Ollama nao estiver rodando, a saida e explicita e o comando termina bem:

```text
Ollama nao respondeu em http://localhost:11434/v1.
...
Nada executado. Preencha os slides com [PREENCHER apos rodar make demo-local].
```

Com Ollama no ar, a tabela mostra tarefa, OK, latencia, tokens e tokens/s, e um
resumo por modelo. Compare com a nuvem (opcional):

```bash
export CLOUD_BASE_URL="https://api.exemplo.com/v1"
export CLOUD_MODEL="modelo-da-nuvem"
export CLOUD_API_KEY="..."
make demo-local
```

Resultado real desta maquina: `[PREENCHER apos rodar make demo-local]` (Ollama
nao estava instalado no momento da criacao).

## 5. Fechamento (30 s)

- Local: privacidade, custo zero, offline; qualidade/velocidade/contexto menores.
- Nuvem: qualidade e contexto maiores; custo e dados fora da maquina.
- Use local para dados sensiveis e tarefas simples; nuvem para raciocinio
  complexo; combine os dois quando fizer sentido.
- Rodar local nao dispensa permissoes: o agente continua executando ferramentas.

## Checklist final da demo

```bash
make test
make lint
make demo-contexto
make demo-mcp
make demo-ci
make demo-local
```

