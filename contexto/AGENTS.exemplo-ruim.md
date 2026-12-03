# CONTEXTO INCHADO — EXEMPLO RUIM (nao usar como instrucao)

> Este arquivo existe apenas para comparar custo de contexto com o `AGENTS.md`
> enxuto. Ele mistura historia, tutoriais, opinioes e repeticoes que um agente
> nao precisa carregar em toda sessao.

## 1. Historia do projeto

O projeto agentes-lab nasceu de uma ideia apresentada em uma disciplina de
Engenharia de Software. A proposta original era demonstrar como agentes de
programacao funcionam na pratica, sem esconder o custo de contexto, sem fingir
que modelos locais sao gratuitos e sem ignorar os riscos de seguranca.

Desde o primeiro rascunho, houve discussoes sobre quais modulos incluir. Algumas
pessoas queriam um chatbot, outras queriam um servidor web, outras queriam um
jogo. No final, decidiu-se por uma CLI de lista de tarefas porque ela e pequena,
facil de explicar e permite introduzir bugs de forma controlada.

A escolha do nome "agentes-lab" foi debatida. Alternativas incluíam
"agent-lab", "agentops-demo", "contexto-feliz" e "open-code-playground". Nenhuma
delas foi considerada melhor do que o nome atual. Essa informacao nao ajuda o
agente a escrever codigo e existe aqui apenas para ocupar tokens.

## 2. Filosofia geral de desenvolvimento

Acreditamos que software deve ser simples, legivel, testavel e documentado.
Acreditamos que testes automatizados sao importantes. Acreditamos que revisao
de codigo e importante. Acreditamos que seguranca e importante. Acreditamos que
acessibilidade e importante. Acreditamos que performance e importante, mas nao
a qualquer custo. Acreditamos que simplicidade vence complexidade acidental.

Sempre que possivel, prefira clareza. Sempre que possivel, prefira funcoes
pequenas. Sempre que possivel, prefira nomes descritivos. Sempre que possivel,
evite dependencias desnecessarias. Sempre que possivel, escreva testes antes de
corrigir bugs. Sempre que possivel, rode o linter antes de commitar.

Essas recomendacoes sao genericas. Elas se aplicam a quase qualquer projeto e,
por isso mesmo, nao precisam estar no contexto de toda tarefa. O agente ja sabe
que codigo deve ser legivel; repetir isso gasta tokens sem mudar o resultado.

## 3. Guia detalhado de instalacao

1. Abra o terminal.
2. Verifique a versao do Python com `python3 --version`.
3. Se a versao for menor que 3.12, instale uma versao mais nova.
4. Crie um ambiente virtual com `python3 -m venv .venv`.
5. Ative o ambiente virtual com `source .venv/bin/activate`.
6. Atualize o pip com `python -m pip install --upgrade pip`.
7. Instale as dependencias com `pip install -e ".[dev]"`.
8. Rode os testes com `pytest`.
9. Rode o linter com `ruff check .`.
10. Rode o formatador com `ruff format .`.

Na maioria dos casos, `make setup`, `make test` e `make lint` bastam. O passo a
passo acima e redundante com o Makefile e com o README. Novamente: informacao
duplicada custa contexto e nao evita erros.

## 4. Convencoes de estilo

- Use quatro espacos para indentacao.
- Use aspas duplas ou simples, mas seja consistente.
- Use nomes de variaveis em portugues ou ingles, mas seja consistente.
- Nao use abreviacoes obscuras.
- Nao use numeros magicos.
- Nao use `except:` sem tipo.
- Nao use `eval` sem necessidade.
- Nao use `exec` sem necessidade.
- Nao use `os.system` sem necessidade.
- Nao use `shell=True` sem necessidade.
- Nao use bibliotecas abandonadas.
- Nao use dependencias que exijam GPU.
- Nao use dados reais de pessoas.
- Nao use credenciais em codigo.
- Nao use caminhos absolutos especificos da maquina.
- Nao use `print` em bibliotecas.
- Use `logging` quando fizer sentido.
- Use `pathlib` em vez de concatenacao de strings.
- Use `json` da biblioteca padrao para JSON.
- Use `argparse` para CLIs.
- Use `pytest` para testes.
- Use `ruff` para lint e formatacao.
- Use type hints.
- Use docstrings curtas.
- Use nomes em ASCII no codigo.
- Use UTF-8 na leitura e escrita de arquivos.

Todas essas regras sao razoaveis, mas a maioria ja e coberta pelo ruff, pelo
bom senso ou pelo restante do repositorio. Um agente que le 40 regras genericas
gasta atencao que poderia ser usada para entender o problema real.

## 5. Descricao linha a linha do app

O arquivo `src/agentes_lab/tarefas.py` contem funcoes para carregar, salvar,
adicionar, listar, concluir e remover tarefas. O arquivo `cli.py` cria um parser
com subcomandos. O arquivo `tests/test_tarefas.py` testa o comportamento. O
arquivo `README.md` explica como rodar. O arquivo `Makefile` define atalhos.

Existem tres bugs intencionais. O primeiro esta em `concluir`. O segundo esta em
`listar`. O terceiro esta em `adicionar`. Os bugs estao documentados em
`docs/DEMO.md` e marcados com `xfail` nos testes. Isso e proposital. Nao trate
os bugs como acidentes. Nao corrija os bugs sem avisar. Nao apague os testes.

O banco de dados padrao e `.tarefas.json`. Ele pode ser alterado pela variavel
de ambiente `AGENTES_LAB_DB`. O formato e uma lista de objetos com as chaves
`titulo` e `feita`. Nao ha suporte a prioridades, prazos, etiquetas ou anexos.
Se voce acha que deveria haver, lembre-se de que o objetivo e didatico.

## 6. Explicacao sobre MCP

MCP significa Model Context Protocol. Ele padroniza como modelos acessam
ferramentas, recursos e prompts. Existem servidores locais e remotos. Existem
transportes stdio e HTTP. Existem ferramentas, recursos e prompts. Existem
consideracoes de seguranca. Existem bibliotecas em varias linguagens.

Essa explicacao aparece de novo no `mcp/README.md`, com mais detalhes e com
exemplos especificos do projeto. Repeti-la aqui aumenta o contexto inicial sem
necessidade. O agente pode consultar o README quando a tarefa for sobre MCP.

## 7. Explicacao sobre CI/CD

CI significa integracao continua. CD significa entrega ou implantacao continua.
GitHub Actions e uma plataforma de automacao. Workflows sao arquivos YAML.
Jobs rodam em runners. Steps rodam comandos. Permissoes devem ser minimas.
Segredos devem ficar em secrets. Pull requests podem ser revisados por agentes.

Novamente, isso esta documentado no README e nos workflows. Nao precisa estar
nas instrucoes globais. Quando a tarefa for sobre CI, o agente deve ler o
workflow relevante e a documentacao oficial.

## 8. Explicacao sobre modelos locais

Ollama permite rodar modelos localmente. Modelos locais oferecem privacidade,
custo zero por token e funcionamento offline. Eles tambem podem ser mais lentos,
ter menor qualidade e exigir memoria. O contexto padrao pode ser pequeno. Use
`num_ctx` para aumentar. Gemma 4 tem varias tags e tamanhos. Verifique a tag
real antes de baixar. Nao presuma que todas as tags existem.

Esse texto tambem e redundante com `local/README.md`. Ele esta aqui para deixar
o exemplo ruim realisticamente inchado, como acontece em repositorios reais que
acumulam decisoes, atas de reuniao e tutoriais no arquivo de instrucoes.

## 9. Atas de reuniao resumidas

Reuniao 1: definimos o escopo. Reuniao 2: discutimos os modulos. Reuniao 3:
escolhemos o app de tarefas. Reuniao 4: revisamos os slides. Reuniao 5: testamos
a demo. Reuniao 6: ajustamos o tempo. Reuniao 7: discutimos seguranca. Reuniao
8: discutimos o benchmark. Reuniao 9: ensaiamos a apresentacao. Reuniao 10:
decidimos nao adicionar mais funcionalidades.

Nenhuma dessas atas muda o que o agente deve fazer ao corrigir um bug. Elas sao
exatamente o tipo de conteudo que deve ficar em um arquivo separado, consultado
sob demanda, e nao no contexto carregado em toda interacao.

## 10. Checklist extenso

- [ ] O ambiente virtual esta criado?
- [ ] As dependencias estao instaladas?
- [ ] Os testes passam?
- [ ] O linter passa?
- [ ] O formatador passa?
- [ ] O README esta atualizado?
- [ ] Os slides estao atualizados?
- [ ] O roteiro esta atualizado?
- [ ] O workflow esta valido?
- [ ] O segredo esta configurado?
- [ ] O modelo foi confirmado?
- [ ] O benchmark foi rodado?
- [ ] Os resultados foram copiados?
- [ ] Os placeholders foram removidos?
- [ ] O commit tem mensagem descritiva?
- [ ] O push foi feito?
- [ ] A apresentacao foi ensaiada?
- [ ] O tempo foi cronometrado?
- [ ] As perguntas foram antecipadas?
- [ ] O backup foi testado?

Um checklist tao longo raramente e seguido por completo e ocupa contexto em
todas as tarefas, inclusive nas que nada tem a ver com a apresentacao.

## 11. Repeticao final

Simplicidade. Clareza. Testes. Seguranca. Privacidade. Custo. Contexto.
Ferramentas. Permissoes. Documentacao. Revisao. Benchmark. Apresentacao.
Simplicidade. Clareza. Testes. Seguranca. Privacidade. Custo. Contexto.
Ferramentas. Permissoes. Documentacao. Revisao. Benchmark. Apresentacao.
Simplicidade. Clareza. Testes. Seguranca. Privacidade. Custo. Contexto.
Ferramentas. Permissoes. Documentacao. Revisao. Benchmark. Apresentacao.

Fim do exemplo ruim. O contraste com `AGENTS.md` e medido por
`contexto/token_report.py`.
