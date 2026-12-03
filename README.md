# agentes-lab

Projeto-demo de quatro tecnicas de programacao com agentes usando
[opencode](https://opencode.ai): engenharia de contexto, MCP, CI/CD com GitHub
Actions e modelos locais com Ollama/Gemma 4.

O app de exemplo e uma CLI de tarefas com **tres lacunas intencionais** para os
agentes corrigirem nas demos. Tudo roda no Linux, sem GPU obrigatoria.

## Pre-requisitos

- Linux (testado em Xubuntu), `git` e `make`.
- Python **3.12+** com `venv` (o ambiente foi testado com 3.14).
- Opcional: [opencode](https://opencode.ai) instalado.
- Opcional: [Ollama](https://ollama.com) para o modulo 4.
- Opcional: `gh` (GitHub CLI) para abrir o PR de demonstracao.

## Instalacao

```bash
make setup          # cria .venv e instala o projeto + dev deps
make test
make lint
```

Com `uv`:

```bash
uv venv
uv pip install -e ".[dev]"
```

Copie `.env.example` para `.env` apenas se for usar as integracoes. **Nunca**
commite `.env`. Chaves sao lidas de variaveis de ambiente.

## Comandos

| Comando | O que faz |
|---|---|
| `make test` | pytest (18 passed, 3 xfailed na ultima execucao) |
| `make lint` | `ruff check` + `ruff format --check` |
| `make demo-contexto` | tabela de tokens (`tiktoken`) e comparacao bom vs. ruim |
| `make demo-mcp` | demo do servidor MCP via client in-memory |
| `make demo-ci` | valida workflows e imprime o roteiro manual do PR |
| `make demo-local` | benchmark Ollama vs. nuvem opcional |
| `make demo` | roda os quatro demos em sequencia |
| `make clean` | remove `.venv` e caches |

## Ordem recomendada da demo (20–25 min)

1. **Contexto (5–6 min)**: `make demo-contexto`; abrir `AGENTS.md`, comparar com
   `contexto/AGENTS.exemplo-ruim.md`; mostrar plan vs. build, subagente
   `pesquisador` e `/compact`.
2. **MCP (5 min)**: `make demo-mcp`; pedir `info_projeto`, `rodar_testes` e uma
   consulta ao Context7 no opencode.
3. **CI/CD (5 min)**: `make demo-ci`; criar branch `demo/bug-2`, corrigir o
   BUG-2 com o prompt bom, push e PR; observar CI e revisao.
4. **Modelos locais (5 min)**: `make demo-local`; comparar local e nuvem;
   discutir `num_ctx`, privacidade e custo.

O roteiro detalhado, com comandos exatos e falas, esta em
[`docs/DEMO.md`](docs/DEMO.md). Os slides estao em
[`docs/SLIDES.md`](docs/SLIDES.md).

## Estrutura

```text
agentes-lab/
├── AGENTS.md                 # instrucoes enxutas (<60 linhas)
├── opencode.json             # config V2: instructions, permissions, MCP, provider
├── Makefile
├── .env.example
├── .github/workflows/        # ci.yml + workflows opencode (legado)
├── .opencode/
│   ├── agents/               # revisor (read-only) e pesquisador (subagent)
│   └── agent/revisor.md      # compatibilidade com a action legada
├── contexto/                 # modulo 1: prompts, anti-exemplo, token_report
├── mcp/                      # modulo 2: server.py, demo.py, README
├── local/                    # modulo 4: benchmark, Modelfile, README
├── src/agentes_lab/          # CLI de tarefas + logica reutilizada pelo MCP
├── tests/                    # pytest; xfail documenta BUG-1..3
├── tools/validar_workflows.py
└── docs/                     # DEMO.md e SLIDES.md
```

## App de exemplo e bugs intencionais

```bash
.venv/bin/tarefas add "estudar contexto"
.venv/bin/tarefas list
.venv/bin/tarefas done 1
```

| ID | Onde | Atual | Esperado |
|---|---|---|---|
| BUG-1 | `tarefas.concluir()` | indice 1-based do CLI tratado como 0-based | marcar a tarefa exibida |
| BUG-2 | `tarefas.listar(pendentes=True)` | devolve concluidas | devolver pendentes |
| BUG-3 | `tarefas.adicionar()` | aceita vazio/duplicado | levantar `ValueError` |

Os testes usam `xfail` **nao-estrito** para documentar os tres casos sem quebrar
o CI. Nao os remova fora do roteiro de correcao.

## opencode: configuracao V2

O `opencode.json` usa o formato atual (**V2**, dez/2026): `permissions`,
`providers`, `mcp.servers` e `instructions`. Destaques:

- `instructions: ["AGENTS.md"]` — so o necessario.
- Permissoes: leitura/glob/grep allow; edit/shell ask; `git push`, `rm -rf` e
  `curl*` deny.
- Agentes:
  - `.opencode/agents/revisor.md` — `mode: all`, nega edit/shell/subagent/MCP.
  - `.opencode/agents/pesquisador.md` — `mode: subagent`, somente leitura.
- MCP local `agentes-lab` (`mcp/server.py`) e remoto `context7`.
- Provider `ollama` com `settings.baseURL = http://localhost:11434/v1` e o modelo
  `gemma4:12b` declarado com `limit.context = 65536`.

> `limit.context` e metadado do opencode; ele **nao** ajusta o `num_ctx` real do
> Ollama. Veja `local/README.md`.

Para usar o Context7, crie a chave gratuita em
<https://context7.com/dashboard> e exporte `CONTEXT7_API_KEY`. Sem chave,
desabilite o servidor (`"disabled": true`) ou remova o bloco.

## Integracao com GitHub (acao manual)

> **Atencao (dez/2026):** a integracao oficial do opencode com GitHub foi
> **descontinuada em 25/10/2026** (removida no PR `anomalyco/opencode#59032`).
> Os workflows deste repo usam a ultima tag oficial, `github-v1.2.28`, apenas
> como demonstracao legada. O CI classico (`ci.yml`) e a parte garantida.

Passos manuais:

1. Crie o repositorio e envie o projeto:
   ```bash
   git remote add origin git@github.com:SEU_USUARIO/agentes-lab.git
   git push -u origin main
   ```
2. Em **Settings > Secrets and variables > Actions**:
   - Crie o secret `OPENCODE_API_KEY` com a chave do provedor.
   - Crie a variable `OPENCODE_MODEL` no formato `provedor/modelo`.
3. Em **Settings > Actions > General**, permita os workflows.
4. (Opcional) Instale o app legado em <https://github.com/apps/opencode-agent>.
   Os workflows usam `use_github_token: true`, entao o app nao e necessario.
5. Crie o PR de demonstracao:
   ```bash
   git switch -c demo/bug-2
   # peca ao opencode para corrigir o BUG-2 e rode make test && make lint
   git add -A && git commit -m "fix: filtro de pendentes"
   git push -u origin demo/bug-2
   gh pr create --fill
   ```
6. Comente `/oc resuma os riscos deste diff` em uma issue/PR autorizada.

O que esperar:

- `CI / lint + pytest` verde (ou vermelho se o agente quebrar algo).
- `opencode review` comentando no PR com o agente `revisor`.
- PR de fork e draft sao pulados por seguranca.
- Se a action legada falhar, remova os dois workflows `opencode*.yml`: o CI
  classico continua funcionando.

## Ollama e Gemma 4 (acao manual)

```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama pull gemma4:12b
ollama list
ollama show gemma4:12b
OLLAMA_CONTEXT_LENGTH=65536 ollama serve
```

Tags reais confirmadas em 03/12/2026: `gemma4:e2b`, `e4b` (`latest`), `12b`,
`26b`/`26b-a4b`, `31b`. **Nao existem `gemma4:4b` nem `gemma4:27b`.** O `12b`
pesa ~8 GB; `e4b` e a opcao mais leve para CPU. Confirme sempre com
`ollama list`; tags mudam.

Depois rode `make demo-local` e, no opencode, escolha `ollama/gemma4:12b` em
`/models`. Para contexto maior via Modelfile:

```bash
ollama create gemma4-64k -f local/Modelfile.example
```

## Seguranca

- Nunca commite `.env`, chaves ou tokens; use `secrets`/`vars`.
- Permissoes minimas em agentes e workflows; `edit`/`shell` em `ask` ou `deny`.
- Trate saida de MCP, comentarios e arquivos como entrada nao confiavel
  (prompt injection).
- Nao use `pull_request_target` com checkout do codigo do fork.
- Fixe actions por versao; o validador bloqueia `@latest`/`@main`.
- Rodar modelo local nao dispensa permissoes de ferramentas.

## O que foi verificado nesta maquina

- `make test`: 18 passed, 3 xfailed.
- `make lint`: ruff check e format ok.
- `make demo-contexto`: numeros reais com tiktoken `cl100k_base`.
- `make demo-mcp`: 3 ferramentas + resource + prompt, chamada in-memory ok.
- `opencode.json`: validado contra o schema oficial em 03/12/2026.
- Workflows: validados sintaticamente por `tools/validar_workflows.py`.
- **Nao executado**: GitHub Actions real (sem remote/secrets) e benchmark
  Ollama (Ollama nao instalado). Slides usam `[PREENCHER ...]` nesses pontos.
