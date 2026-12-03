# Modulo 2 — MCP e ferramentas externas

## O que e MCP

Model Context Protocol (MCP) e um protocolo aberto para conectar um cliente
(opencode) a servidores que expoem ferramentas, recursos e prompts. O modelo
nao "ve" o mundo real: ele so consegue agir por meio de ferramentas que o
cliente disponibiliza.

Arquitetura, em uma frase por papel:

```text
openCode (host/cliente)  <--stdio ou HTTP-->  servidor MCP  -->  app/API/arquivo
```

- **Host/cliente**: mantem a sessao, escolhe as ferramentas e aplica permissoes.
- **Servidor**: declara ferramentas e executa a acao real.
- **Transporte**: `stdio` para processo local; HTTP (Streamable HTTP) para remoto.

## Tool, resource e prompt

| Primitiva | O que e | Quem decide usar |
|---|---|---|
| **Tool** | funcao com efeito (listar, rodar, consultar) | modelo |
| **Resource** | dado passivo/read-only enderecado por URI | aplicacao/cliente |
| **Prompt** | template de instrucao reutilizavel | usuario |

## Nosso servidor (`mcp/server.py`)

Usa o SDK oficial Python `mcp` **2.x** (`from mcp.server import MCPServer`; o
antigo `FastMCP` foi renomeado). Transporte: stdio. Nada e escrito em stdout
fora do protocolo.

| Ferramenta | Retorno |
|---|---|
| `listar_tarefas(pendentes=False)` | tarefas do CLI (herda BUG-2 quando `pendentes=True`) |
| `rodar_testes()` | `ok`, `codigo`, `resumo` e ultimas linhas do pytest |
| `info_projeto()` | versao, modulos, comandos e bugs intencionais |

Extras: resource `agentes-lab://projeto` e prompt `revisar_tarefas`.

Testar sem opencode:

```bash
make demo-mcp
.venv/bin/python -m pytest tests/test_mcp_tools.py -q
```

O demo usa o client in-memory oficial (`from mcp import Client`), sem porta e
sem subprocesso. O opencode usa o mesmo servidor via stdio.

## Configuracao no opencode (V2)

```jsonc
{
  "mcp": {
    "servers": {
      "agentes-lab": {
        "type": "local",
        "command": [".venv/bin/python", "mcp/server.py"],
        "cwd": ".",
        "timeout": 120
      },
      "context7": {
        "type": "remote",
        "url": "https://mcp.context7.com/mcp",
        "oauth": false,
        "headers": { "Authorization": "Bearer {env:CONTEXT7_API_KEY}" }
      }
    }
  }
}
```

Observacoes atuais (dez/2026):

- O V2 usa `mcp.servers`; nao use `enabled`. Para manter configurado sem
  conectar, use `"disabled": true`.
- O Context7 e gratuito, mas a chave (tambem gratuita) e recomendada:
  <https://context7.com/dashboard>. Sem chave, remova o bloco `headers` ou
  desabilite o servidor.
- Segredos sempre via `{env:NOME}`; nunca no JSON.

## Custo de contexto das ferramentas

As definicoes (nome, descricao e schema) entram no contexto do modelo **em toda
sessao** em que o servidor e habilitado. Tres consequencias praticas:

1. Descricoes curtas e schemas pequenos custam menos que ferramentas genericas.
2. Servidores que voce nao usa devem ficar `disabled`.
3. Habilite MCPs so para agentes que precisam. No V2, use `permissions` com a
   acao `<servidor>_<ferramenta>` para negar/allow/ask, por exemplo:

```jsonc
{
  "permissions": [
    { "action": "context7_*", "resource": "*", "effect": "deny" }
  ]
}
```

O painel de contexto do opencode mostra o crescimento depois de habilitar MCPs;
compare antes/depois e prefira poucas ferramentas bem descritas.

## Demo ao vivo

1. `make demo-mcp` — mostra as ferramentas e chama `info_projeto`,
   `listar_tarefas` e `rodar_testes` via protocolo MCP.
2. No opencode, peca algo que **so** e possivel pela ferramenta:

```text
Use a ferramenta info_projeto do servidor MCP agentes-lab e me diga quais
bugs intencionais existem e onde esta a fonte deles. Nao leia arquivos.
```

3. Depois peca:

```text
Use rodar_testes do MCP agentes-lab e resuma o resultado em 2 linhas.
```

Se o agente responder sem chamar a ferramenta, reforce: "chame a tool
`info_projeto`; nao responda de memoria".

## Seguranca

- **Permissoes**: a ultima regra que casa vence. Negue por padrao o que o agente
  nao precisa; mantenha `edit`/`shell` em `ask` ou `deny` para revisores.
- **Confie so em servidores conhecidos**: verifique autor, repositorio, nome
  exato do pacote e versao. Fixe versoes; desconfie de typosquatting.
- **Prompt injection via ferramentas**: descricoes, resultados e recursos sao
  entrada nao confiavel. Uma ferramenta pode tentar instruir o modelo a chamar
  outra ou a vazar dados; trate todo texto vindo de MCP como dado, nao ordem.
- **stdio nao e sandbox**: o servidor local roda com os seus privilegios. De a
  ele apenas o filesystem/rede/credenciais necessarios.
- **Segredos**: use variaveis de ambiente por servidor; nao reutilize tokens
  entre servicos e nao aceite tokens emitidos para outro publico.
- **Menor privilegio**: prefira ferramentas com parametros fechados (como
  `rodar_testes()`, sem argumentos) a ferramentas que aceitam shell livre.

## Testes

`tests/test_mcp_tools.py` testa as funcoes puras que o servidor registra:
armazenamento, `info_projeto`, resumo do pytest e `rodar_testes` com
subprocesso simulado. O `make demo-mcp` valida o caminho MCP real in-memory.
