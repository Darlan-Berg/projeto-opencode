# Prompt bom — validacao

Corrija o BUG-3: `tarefas.adicionar()` deve rejeitar titulo vazio (ou so espacos)
e titulo duplicado (comparando sem diferenciar maiusculas e espacos nas pontas).

Contexto:
@src/agentes_lab/tarefas.py
@tests/test_tarefas.py

Restricoes:
- Levante `ValueError` com mensagem em portugues.
- Preserve titulos validos como o usuario digitou.
- Nao altere `remover` nem `concluir`.
- Mantenha os `xfail` de BUG-1 e BUG-2.

Criterio de aceite: teste novo cobre vazio e duplicado; `make test` e
`make lint` passam; nenhum arquivo fora dos dois citados e alterado.

Formato da resposta: lista de mudancas, diff e saida dos comandos.
