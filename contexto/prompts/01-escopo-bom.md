# Prompt bom — bug no filtro

Corrija o BUG-2 documentado em `docs/DEMO.md`: `tarefas.listar(pendentes=True)`
devolve tarefas concluidas em vez de pendentes.

Contexto:
@src/agentes_lab/tarefas.py
@tests/test_tarefas.py

Regras:
- Nao altere a assinatura publica de `listar`.
- Nao remova nem torne `strict` o `xfail` de `test_listar_pendentes_exclui_concluidas`.
- Adicione ou ajuste um teste que cubra pendentes e concluidas juntas.

Criterio de aceite: `make test` e `make lint` passam; o teste antes `xfail`
passa a passar (XPASS nao-strict) e os demais continuam verdes.

Formato da resposta: diff resumido, arquivos tocados e saida dos dois comandos.
