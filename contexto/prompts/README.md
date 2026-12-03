# Prompts: ruim vs. bom

Cada par resolve a mesma tarefa com niveis diferentes de contexto e precisao.

| Par | Tarefa | O que muda no prompt bom |
|---|---|---|
| `01-escopo-*` | Corrigir BUG-2 | arquivos via `@`, causa, restricoes, criterio de aceite, formato |
| `02-arquivo-*` | Explicar `concluir` | escopo fechado, arquivos exatos, limite de linhas |
| `03-saida-*` | Corrigir BUG-3 | regra de negocio, testes, arquivos permitidos, formato |

Regras praticas:

1. Diga o que esta errado e onde; nao peca "consertar tudo".
2. Referencie arquivos com `@` em vez de colar o repositorio inteiro.
3. Defina criterio de aceite verificavel (`make test`, `make lint`).
4. Defina o formato da resposta (diff, lista, limite de linhas).
5. Diga o que NAO pode mudar.

O script `contexto/token_report.py` mede a diferenca de tokens entre os pares.
