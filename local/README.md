# Modulo 4 — modelos locais com Ollama e Gemma 4

Verificado em **03/12/2026** nas fontes oficiais do Ollama e do opencode. Tags e
versoes mudam; confirme sempre na sua maquina com `ollama list`.

## 1. Instalar o Ollama no Linux

```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama -v
```

Se o servico nao estiver ativo:

```bash
sudo systemctl start ollama
sudo systemctl status ollama
```

## 2. Confirmar a tag do Gemma 4 (nao presuma)

A familia `gemma4` existe no Ollama, mas **nao existe `gemma4:4b` nem
`gemma4:27b`**. As tags reais confirmadas em 03/12/2026:

| Tag | Pesos (tamanho oficial) | Contexto | Observacao |
|---|---|---|---|
| `gemma4:e2b` | 4,6–7,5 GB | 128K | mais leve, viavel em CPU |
| `gemma4:e4b` (latest) | 6,6–9,5 GB | 128K | "effective 4B" |
| `gemma4:12b` | 7,7–8,0 GB | 256K | recomendado para a demo |
| `gemma4:26b`/`26b-a4b` | 16–19 GB | 256K | MoE; precisa de mais RAM |
| `gemma4:31b` | 19–20 GB | 256K | dense; GPU recomendada |

Variantes de quantizacao vistas na pagina de tags: `-it-qat`, `-it-q4_K_M`,
`-it-q8_0`, `-it-bf16` (ex.: `gemma4:12b-it-qat`, `gemma4:12b-it-q4_K_M`).
A quantizacao exata das tags base nao esta rotulada oficialmente.

```bash
ollama pull gemma4:12b
ollama list
ollama show gemma4:12b
ollama ps
```

Alternativas: troque por `gemma4:e4b` (menos RAM) ou `gemma4:26b` (mais
qualidade, mais memoria). Requisitos de memoria **nao** sao publicados por tag:
os numeros acima sao o tamanho dos pesos. Some KV cache/contexto e overhead.
Estimativa pratica (nao oficial): `e4b` ~8–12 GB de RAM; `12b` ~16 GB; `26b`
~32 GB. Em CPU funciona, mas fica mais lento.

## 3. Configuracao no opencode (V2)

O provider local ja esta em `opencode.json`:

```jsonc
{
  "providers": {
    "ollama": {
      "settings": { "baseURL": "http://localhost:11434/v1" },
      "models": {
        "gemma4:12b": {
          "name": "Gemma 4 12B (local)",
          "limit": { "context": 65536, "output": 8192 }
        }
      }
    }
  }
}
```

O endpoint e compativel com OpenAI (`/v1/chat/completions`), a chave e ignorada
(pode usar `ollama`) e o nome do modelo e a propria tag. Para selecionar no
opencode, use o seletor de modelos (`/models`) ou referencie
`ollama/gemma4:12b` ao iniciar. O provider embutido `ollama` descobre modelos
automaticamente; declarar o modelo acima so documenta o limite de contexto.

## 4. Por que `num_ctx` importa

Agentes enviam instrucoes, arquivos, historico e definicoes de ferramentas em
toda chamada. O Ollama usa um contexto padrao pequeno (a FAQ oficial cita 4096;
a pagina de context length diz que o padrao varia com a VRAM), o que trunca a
sessao e faz o agente "esquecer" combinacoes. A integracao oficial do Ollama com
o opencode recomenda **64k ou mais**.

O endpoint OpenAI **nao tem campo para definir `num_ctx`**. Opcoes reais:

1. Variavel de ambiente ao subir o servidor:

```bash
OLLAMA_CONTEXT_LENGTH=65536 ollama serve
```

2. Modelfile, criando uma variante:

```bash
ollama create gemma4-64k -f local/Modelfile.example
ollama run gemma4-64k
```

Depois use `ollama/gemma4-64k` no opencode.

3. API nativa `/api/chat` aceita `"options": {"num_ctx": 65536}`; nao e o caminho
   do provider OpenAI usado aqui.

`limit.context` no `opencode.json` e metadado para compactacao/planejamento; ele
**nao** altera o `num_ctx` real do Ollama.

## 5. Rodar o benchmark

```bash
make demo-local
```

Sem nuvem, roda apenas o local. Para comparar com a nuvem (opcional):

```bash
export CLOUD_BASE_URL="https://api.exemplo.com/v1"
export CLOUD_MODEL="modelo-da-nuvem"
export CLOUD_API_KEY="..."   # opcional para endpoints locais/proxy
make demo-local
```

Variaveis do local: `OLLAMA_BASE_URL` (padrao `http://localhost:11434/v1`) e
`OLLAMA_MODEL` (padrao `gemma4:12b`). CSV:
`.venv/bin/python local/benchmark.py --csv`.

O script roda 5 tarefas curtas com `temperature=0`, mede latencia, tokens de
saida e tokens/s. Se o Ollama nao responder, imprime instrucoes, encerra com
sucesso e **nao inventa metricas**.

### Resultado nesta maquina

`[PREENCHER apos rodar make demo-local]` — nesta maquina o Ollama nao estava
instalado, entao o benchmark nao foi executado. Nao ha numeros reais para
reportar.

## 6. Pros e contras

| Criterio | Local (Ollama/Gemma 4) | Nuvem |
|---|---|---|
| Privacidade | dados ficam na maquina | dados vao ao provedor |
| Custo por token | zero | pago (ou cota) |
| Offline | sim | nao |
| Qualidade | menor em tarefas complexas | geralmente maior |
| Velocidade | depende de CPU/GPU | depende da rede/provedor |
| Contexto | limitado por RAM/`num_ctx` | maior e gerenciado |
| Setup | download grande e configuracao | chave e endpoint |

Quando usar:

- **Local**: privacidade, offline, prototipos, tarefas simples/repetitivas,
  custo zero e aprendizado de como o agente funciona.
- **Nuvem**: raciocinio complexo, contexto grande, latencia estavel, ferramentas
  melhores e tarefas em que a qualidade justifica o custo.
- **Hibrido**: local para rascunhos e dados sensiveis; nuvem para revisao final
  e mudancas arriscadas.

## 7. Seguranca e privacidade

- Rodar local nao torna o agente automaticamente seguro: ele ainda executa
  ferramentas com os seus privilegios. Mantenha `permissions` restritas.
- Prompts e arquivos enviados ao modelo local ficam no seu disco; em nuvem,
  seguem a politica do provedor. Nao envie segredos.
- Baixe modelos apenas do registro oficial e confira a tag exata.
- `num_ctx` maior consome mais RAM/VRAM; monitore com `ollama ps`.

## Fontes oficiais

- <https://ollama.com/library/gemma4>
- <https://ollama.com/library/gemma4/tags>
- <https://docs.ollama.com/linux>
- <https://docs.ollama.com/api/openai-compatibility>
- <https://docs.ollama.com/context-length>
- <https://docs.ollama.com/modelfile>
- <https://docs.ollama.com/integrations/opencode>
- <https://opencode.ai/docs/providers/>
