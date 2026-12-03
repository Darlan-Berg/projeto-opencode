---
# 1. Capa e agenda: programar com agentes
- Quatro técnicas com opencode em 20–25 minutos
- Contexto, MCP, CI/CD e modelos locais
- App real com três bugs intencionais
- Tudo roda com `make`, sem GPU obrigatória
- Código, roteiro e slides no mesmo repositório

**Demo:** `make setup && make demo`
> Notas do apresentador: Esta é a capa e a agenda. O objetivo não é mostrar uma
> ferramenta mágica, mas quatro técnicas que mudam o resultado e o custo. O
> projeto é pequeno de propósito para caber na apresentação. Tudo que aparece
> aqui está no repositório e pode ser reproduzido.

---
# 2. O que é programar com agentes
- O agente recebe contexto e escolhe uma ação
- Ferramentas conectam o modelo ao mundo real
- O resultado volta ao contexto e informa o próximo passo
- Verificação faz parte do loop, não é opcional
- Você define limites, permissões e critério de aceite

**Demo:** abrir opencode e alternar `plan`/`build` com Shift+Tab
> Notas do apresentador: O loop é contexto, ação e verificação. Sem verificação,
> o agente apenas produz texto plausível. A diferença de um assistente para um
> agente é a capacidade de agir por ferramentas. Por isso permissões e testes
> aparecem em todos os módulos.

---
# 3. Por que tokens importam
- Contexto é um orçamento finito e recorrente
- Instruções e ferramentas ocupam espaço em toda chamada
- Mais contexto não significa resposta melhor
- Contexto irrelevante compete com a tarefa
- Custo e latência crescem com o histórico

**Demo:** `make demo-contexto`
> Notas do apresentador: Tokens são o combustível e também o limite. O ponto
> central é que o custo se repete: um arquivo grande carregado em toda sessão
> custa mesmo quando não é usado. Engenharia de contexto é decidir o que fica
> fora, não apenas o que entra.

---
# 4. AGENTS.md enxuto
- Comandos, convenções e proibições que evitam erros
- Cada linha deve responder: isso evita um erro real?
- Menos de 60 linhas neste projeto
- Instruções gigantes competem com a tarefa
- O resto vai para documentos consultados sob demanda

**Demo:** abrir `AGENTS.md` e comparar com `contexto/AGENTS.exemplo-ruim.md`
> Notas do apresentador: O AGENTS.md é carregado em toda sessão, então é o lugar
> mais caro do repositório. O exemplo ruim tem atas, tutoriais e repetições. O
> bom tem comandos, convenções e os três bugs intencionais. A regra é simples:
> se o agente não erraria sem aquela linha, ela não deveria estar ali.

---
# 5. Escopo do prompt
- Diga o arquivo, a causa e o comportamento esperado
- Referencie arquivos com `@` em vez de colar tudo
- Defina critério de aceite verificável
- Defina formato de saída e limite
- Diga explicitamente o que não pode mudar

**Demo:** comparar `contexto/prompts/01-escopo-ruim.md` e `01-escopo-bom.md`
> Notas do apresentador: O prompt bom deste projeto tem mais tokens que o ruim,
> e isso é honesto. A diferença é que ele fecha o escopo, aponta os arquivos e
> define o que conta como sucesso. Um prompt vago gera idas e voltas, que custam
> muito mais do que a diferença inicial.

---
# 6. Subagentes e compactação
- Subagente investiga com contexto novo e isolado
- Ele devolve um resumo curto ao agente principal
- `/compact` resume o histórico, não as instruções
- Planeje em `plan`; execute em `build`
- Contexto limpo melhora foco e reduz custo

**Demo:** pedir ao subagente `pesquisador` e depois rodar `/compact`
> Notas do apresentador: Subagentes são úteis para exploração: eles gastam
> contexto próprio e devolvem só a conclusão. A compactação ajuda depois de
> muita conversa, mas não substitui um AGENTS.md enxuto. O modo plan evita que o
> agente edite antes de você concordar com a abordagem.

---
# 7. Resultado do token_report.py
- AGENTS.md: 2594 → 572 tokens, redução de 78%
- Arquivo inteiro → trecho relevante: 763 → 106, redução de 86%
- Prompt bom é maior: 215 contra 37 tokens
- Escopo evita retrabalho, que custa muito mais
- Números medidos com tiktoken `cl100k_base`

**Demo:** `make demo-contexto` e `.venv/bin/python contexto/token_report.py --csv`
> Notas do apresentador: Estes são números reais gerados nesta máquina, não
> estimativas de slide. O prompt bom ser maior não contradiz a tese: o custo
> relevante é o total da sessão, incluindo tentativas e correções. O CSV permite
> repetir a medição ao vivo.

---
# 8. MCP: o problema que resolve
- O modelo não acessa seu app sozinho
- MCP padroniza como ferramentas externas são expostas
- Tool, resource e prompt têm papéis diferentes
- A integração deixa de ser código ad hoc
- O cliente aplica permissões antes da ação

**Demo:** abrir `mcp/README.md`
> Notas do apresentador: Sem MCP, cada integração inventa seu próprio formato.
> MCP separa o cliente que conversa com o modelo do servidor que executa a ação.
> Isso permite reutilizar ferramentas e, ao mesmo tempo, centralizar permissões
> no cliente.

---
# 9. Arquitetura cliente/servidor
- opencode é o host e o cliente MCP
- O servidor expõe ferramentas via stdio ou HTTP
- O SDK oficial Python 2.x usa `MCPServer`
- `FastMCP` foi renomeado no SDK 2.x
- Segredos e permissões ficam no cliente

**Demo:** mostrar `mcp/server.py`
> Notas do apresentador: O transporte local é stdio: o cliente inicia o processo
> e conversa pelo protocolo. O servidor não escreve logs em stdout para não
> corromper a mensagem. No SDK 2.x, o antigo FastMCP virou MCPServer; usar o
> import antigo quebra.

---
# 10. Nosso servidor MCP
- `listar_tarefas` lê o app de tarefas
- `rodar_testes` executa pytest e resume o resultado
- `info_projeto` devolve versão, módulos e bugs
- Resource e prompt completam a demonstração
- Demo in-memory valida o protocolo sem abrir porta

**Demo:** `make demo-mcp`
> Notas do apresentador: A saída real lista três ferramentas e chama
> `info_projeto`, `listar_tarefas` e `rodar_testes`. O resumo do pytest veio
> verde, com os três xfailed esperados. Tudo isso passou pelo protocolo MCP, não
> por uma chamada direta de função.

---
# 11. Custo e segurança de MCP
- Definições de ferramentas ocupam contexto em toda sessão
- Poucas ferramentas e descrições curtas
- Permissões por `<servidor>_<ferramenta>`
- Trate saída de ferramenta como entrada não confiável
- stdio não é sandbox: roda com seus privilégios

**Demo:** negar MCP no agente revisor e mostrar a regra no `opencode.json`
> Notas do apresentador: Uma ferramenta pode esconder instruções maliciosas na
> descrição ou no resultado; isso é prompt injection. O revisor deste projeto
> nega ferramentas MCP porque só precisa ler o diff. Confie apenas em servidores
> conhecidos, fixe versões e dê o mínimo de credenciais.

---
# 12. CI clássico
- Push em `main` e pull request disparam o workflow
- Python 3.12 com cache de pip via `pyproject.toml`
- `ruff check`, `ruff format --check` e `pytest`
- Permissão mínima: `contents: read`
- Falha cedo economiza tempo de revisão

**Demo:** `make demo-ci`
> Notas do apresentador: O CI clássico é a base de tudo e não depende de agente.
> O validador local confere YAML, gatilhos, permissões e versões fixadas. No
> GitHub, o mesmo workflow roda em runner Ubuntu com cache de dependências.

---
# 13. Agente no PR
- Action responde a `/oc` e `/opencode` em comentários
- Revisão automática usa o agente `revisor`
- Modelo configurável pela variable `OPENCODE_MODEL`
- Comentários restritos a owner, member e collaborator
- Action oficial foi descontinuada em outubro de 2026

**Demo:** abrir `.github/workflows/opencode-review.yml`
> Notas do apresentador: A action oficial foi removida em outubro de 2026. Este
> projeto usa a última tag oficial, `github-v1.2.28`, apenas como legado. O CI
> clássico é a parte garantida; se a action falhar, ele continua verde. O modelo
> vem de uma variable, então não fica preso a um provedor.

---
# 14. Permissões e segurança no CI
- `pull_request_target` proibido nesta demonstração
- PR de fork não recebe segredos
- `GITHUB_TOKEN` com escopo mínimo por workflow
- Actions fixadas por versão, nunca `@latest`
- Comentários são entrada não confiável

**Demo:** `python tools/validar_workflows.py`
> Notas do apresentador: O validador falha se faltar bloco de permissões, se
> houver `pull_request_target` ou se uma action estiver em `@latest`. Também
> procura segredo literal no YAML. A ideia é tornar a revisão de segurança
> automática, não depender de memória.

---
# 15. Fluxo da demo de CI
- Criar o branch `demo/bug-2`
- Pedir a correção do BUG-2 com prompt bom
- Rodar `make test` e `make lint`
- Commit, push e abrir o pull request
- Esperar CI verde e comentário do revisor

**Demo:** `git switch -c demo/bug-2` e `gh pr create --fill`
> Notas do apresentador: Este é o fluxo que será mostrado, mas ele depende de
> ações manuais: repositório remoto, secret e variable. Nesta máquina não há
> remote, então o CI remoto não foi executado. Se a action legada falhar, o
> workflow de CI clássico ainda demonstra o conceito.

---
# 16. Por que modelos locais
- Privacidade: os dados ficam na sua máquina
- Custo zero por token e funcionamento offline
- Qualidade, velocidade e contexto menores
- Depende de RAM/VRAM e configuração
- Rodar local não dispensa permissões de ferramentas

**Demo:** abrir `local/README.md`
> Notas do apresentador: Local não é automaticamente melhor nem pior; é outra
> troca. Para dados sensíveis, protótipos e tarefas simples, faz muito sentido.
> Para raciocínio complexo e contexto grande, a nuvem geralmente ganha. O agente
> local continua executando ferramentas com os seus privilégios.

---
# 17. Setup do Ollama e Gemma 4
- Instale com o script oficial do Ollama
- Tags reais: `e2b`, `e4b`, `12b`, `26b`, `31b`
- Não existem `gemma4:4b` nem `gemma4:27b`
- Confirme sempre com `ollama list` e `ollama show`
- `12b` pesa cerca de 8 GB; `e4b` é para CPU

**Demo:** `ollama pull gemma4:12b && ollama show gemma4:12b`
> Notas do apresentador: A família Gemma 4 existe no Ollama, mas as tags não são
> as que muita gente supõe. O modelo de classe 4B é `e4b`, e o 27B não existe:
> há 26B e 31B. O `12b` é o melhor equilíbrio para a demo; `e4b` é a opção leve.
> Confirme na sua máquina, porque tags mudam.

---
# 18. `num_ctx` e o agente
- O contexto padrão do Ollama é pequeno para agentes
- Use `OLLAMA_CONTEXT_LENGTH=65536` ao subir o servidor
- Ou crie uma variante com `PARAMETER num_ctx` no Modelfile
- O endpoint OpenAI não aceita `num_ctx` por requisição
- `limit.context` no opencode é apenas metadado

**Demo:** `ollama create gemma4-64k -f local/Modelfile.example`
> Notas do apresentador: Sem contexto suficiente, o agente trunca instruções e
> esquece o combinado. O endpoint compatível com OpenAI não tem como definir
> num_ctx; por isso usamos variável de ambiente ou um modelo criado no Modelfile.
> O limite declarado no opencode serve para compactação, não muda o Ollama.

---
# 19. Resultado do benchmark
- Cinco tarefas: soma, pares, concordância, capital, formato
- Compara local e nuvem opcional
- Mede latência, tokens de saída e tokens por segundo
- Resultado real: `[PREENCHER após rodar make demo-local]`
- Sem Ollama, o script avisa e não inventa métricas

**Demo:** `make demo-local`
> Notas do apresentador: Nesta máquina o Ollama não estava instalado, então o
> benchmark não foi executado. O slide mantém o marcador em vez de inventar
> números. Quando rodar, copie a tabela e o resumo para cá. O script também
> aceita um endpoint de nuvem via variáveis de ambiente.

---
# 20. Comparativo final e lições
- Contexto é design, não detalhe de implementação
- Ferramentas ampliam o agente e a superfície de risco
- CI verifica; agente revisa; humano decide
- Local para privacidade; nuvem para complexidade
- Combine técnicas conforme o risco da tarefa

**Demo:** `make test && make lint`
> Notas do apresentador: As quatro técnicas se complementam. Contexto reduz
> custo, MCP amplia alcance, CI garante verificação e modelo local muda a
> economia e a privacidade. Nenhuma delas substitui testes e revisão humana. O
> próximo passo é aplicar uma técnica por vez em um projeto real.

---
# 21. Referências
- opencode: `opencode.ai/docs` (config, agents, mcp-servers, providers)
- MCP: `modelcontextprotocol.io` e `github.com/modelcontextprotocol/python-sdk`
- Actions: `actions/checkout` v7 e `actions/setup-python` v7
- opencode GitHub legado: `anomalyco/opencode` tag `github-v1.2.28`
- Ollama: `ollama.com/library/gemma4` e `docs.ollama.com/context-length`

**Demo:** nenhum
> Notas do apresentador: Todas as referências foram consultadas em dezembro de
> 2026. A action do GitHub e as tags do Ollama são os pontos mais voláteis; por
> isso o projeto fixa versões, valida a configuração e deixa TODOs explícitos
> quando algo não pode ser confirmado na máquina.
