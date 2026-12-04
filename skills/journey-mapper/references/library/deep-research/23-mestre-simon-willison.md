# Como Simon Willison trabalha com agentes de código (estado de novembro de 2026)

**Data da coleta:** 20/11/2026. Todos os números abaixo foram lidos nessa data, salvo indicação contrária.

Simon Willison trabalha assim: escreve pouco para o agente, mas sempre com uma prova embutida no pedido. Toda sessão começa com "rode os testes" e com "use TDD vermelho/verde" (red/green TDD). Ele manda o agente testar "à mão" (agentic manual testing) e deixar um registro do que executou. O pull request (PR) é a unidade de trabalho, e ele joga fora o que sai ruim. Ele não mantém arquivos de instrução grandes. O conhecimento dele está em prompts curtos, em repositórios-modelo (templates) e no texto de `--help` de ferramentas que ele mesmo construiu para agentes. [Primária] [1][4][5][15][19]

## TL;DR

- **O fluxo dele:** começa com "rode os testes" e "use red/green TDD". Depois o agente faz teste manual com curl, Playwright, Rodney ou Showboat, deixando um documento com comandos e saídas reais. Por fim ele avalia num PR: se está bom, entra; se está quase, ele corrige com um prompt; se está ruim, descarta. Desde a virada de novembro de 2025 ele admite que não lê mais todas as linhas, e se apoia nessas provas. No Lenny's Podcast (post de 02/04/2026) ele descreve essa virada assim: o código passou a fazer, "almost all of the time it does what you told it to do". [Primária] [3][4][5][8][15][16][48]
- **Instruções e skills:** o que ele publicou é mínimo. Há um AGENTS.md de cerca de 26 linhas no repositório `simonw/research`, um AGENTS.md e um CLAUDE.md no código do blog, e um plano (issue de 17/09/2026) para um AGENTS.md de segurança no Datasette. Ele defende skills como formato desde out/2025, mas não encontrei uma biblioteca pública de skills de autoria dele. [Primária] [27][28][29][30][31][32]
- **Para você, que não programa:** ele diz que fazer vibe coding (programar sem olhar o código) é ótimo para ferramentas pessoais e irresponsável quando o software lida com dados de outras pessoas. O que ele mais valoriza é que alguém tenha *usado* o produto por semanas. Isso combina com o seu papel de juiz pelo uso. A tradução prática está na seção 8. [Primária] [16][24]

---

## 1. O fluxo de trabalho real, do pedido ao código entregue

**Planejamento e pesquisa antes de construir.** Desde 2025 ele trata planejar com antecedência como uma das práticas que fazem o agente render. Começar com um plano de alto nível dá muito mais certo do que sair improvisando. [Primária] "Vibe engineering", Simon Willison, 07/10/2025 [25]. Em 2025 ele já usava o LLM na fase de pesquisa inicial e pedia opções antes de decidir. [Primária] "Here's how I use LLMs to help me write code", 11/03/2025 [23]. Hoje ele usa agentes também para pesquisa assíncrona num repositório separado, onde o agente investiga uma pergunta, escreve código de experimento e devolve um relatório. [Primária] "Code research projects with async coding agents like Claude Code and Codex", 06/11/2025 [29].

**Especificação primeiro, construção em commits pequenos.** Um exemplo completo e público é o `llm-coding-agent`, de 02/07/2026. Ele usou só dois prompts. O primeiro pedia que o agente escrevesse um `spec.md`. O segundo pedia para fazer commit da especificação e construir "usando red/green TDD" numa série de commits sensatos, cada um com testes passando e documentação atualizada, testando manualmente de vez em quando com a chave de API do ambiente. Partiu do template `python-lib-template-repository`. [Primária] "Release: llm-coding-agent 0.1a0", 02/07/2026 [21].

**O que ele escreve para o agente.** Os prompts dele são curtos e cheios de jargão que o modelo já entende:

- **"First run the tests"** ("primeiro rode os testes") no início de toda sessão em projeto existente. Segundo ele, isso força o agente a descobrir como rodar a suíte, torna quase certo que ele vai rodá-la de novo depois e dá uma noção do tamanho do projeto. [Primária] "First run the tests", guia Agentic Engineering Patterns [4]
- **"Use red/green TDD"**, que descreve como uma instrução de "uns cinco tokens". [Primária] Fireside chat no Pragmatic Summit, publicado em 14/03/2026 [15]
- **Usar outro repositório como referência.** Exemplo: "Clone simonw/simonwillisonblog from github to /tmp for reference". Na explicação dele, é o atalho mais poderoso para comunicar um conceito complexo com pouco texto. [Primária] "Adding a new content type to my blog-to-newsletter tool" [12]
- **Combinar exemplos que já funcionam.** Ele mantém um "acervo" (hoard) de soluções e manda o agente construir algo novo juntando dois ou mais exemplos prontos. [Primária] "Hoard things you know how to do" [9]
- **Retomar uma sessão pelo Git.** Pedir ao agente que olhe as mudanças recentes faz com que ele rode `git log` e carregue o contexto do que vinha sendo feito. [Primária] "Using Git with coding agents" [10]

**Como divide o trabalho.** São três modos:

- **Subagentes (subagents)** para tarefas grandes. A justificativa dele é poupar o contexto principal. Ele adverte contra criar dezenas de subagentes especialistas, porque o agente principal consegue revisar o próprio trabalho se tiver tokens sobrando. [Primária] "Subagents" [11]
- **Agentes em paralelo** desde out/2025: vários terminais com agentes diferentes em diretórios diferentes, além de agentes na nuvem. Ele usa isso para pesquisa, manutenção e trabalho dirigido. [Primária] "Embracing the parallel coding agent lifestyle", 05/10/2025 [26]
- **Agente na nuvem, pelo celular.** Usa o Claude Code for web porque ele roda num contêiner da Anthropic, o que limita o estrago de um ataque. [Primária] [15]

**Como confere.** Em três camadas:

1. Testes automáticos escritos antes do código, com a falha observada antes da correção. [Primária] [3]
2. Teste manual feito pelo agente: `python -c` para bibliotecas, servidor de desenvolvimento mais `curl` para APIs, Playwright ou Rodney com capturas de tela para interfaces web. [Primária] "Agentic manual testing" [5]
3. Um documento de prova feito com Showboat, cujo comando `exec` grava o comando *e* a saída real. Segundo ele, isso existe para desencorajar o agente de escrever o que *esperava* que tivesse acontecido. [Primária] [5][20]

Além disso, ele mantém o hábito de acompanhar o agente enquanto ele trabalha, corrigindo a rota no meio e enfileirando ideias novas. [Primária] "GIF optimization tool using WebAssembly and Gifsicle" [13]

**Quando descarta e recomeça.** A regra dele para melhorias de código é avaliar o resultado num PR: se está bom, entra; se está quase, ele diz o que mudar; se está ruim, "throw it away". [Primária] "AI should help us produce better code" [8]. Como escrever código ficou barato, ele também roda vários experimentos ao mesmo tempo e escolhe o melhor. [Primária] [8]. Quando um modelo falha numa tarefa, ele guarda a tarefa e tenta de novo seis meses depois. [Primária] [15]

**Entrega.** Em nov/2026 ele diz que a maioria das mudanças nos projetos dele chega como PRs abertos pelo Claude Code ou pelo Codex. O PR é a unidade de trabalho dele: agrupa commits, registra decisões e só é mesclado quando a funcionalidade está pronta. [Primária] "Hide your slop PR descriptions behind <details><summary>", 09/11/2026 [19]

## 2. Arquivos de instrução e skills que ele publicou

| Artefato | O que contém | Tamanho (lido em 20/11/2026) | Status |
|---|---|---|---|
| `simonw/research` AGENTS.md [30] | Mandar o agente criar uma pasta por projeto; manter `notes.md` durante o trabalho; escrever `README.md` no fim; fazer commit só da pasta (notas, README, código, `git diff` em vez de cópia de repositório alheio); não criar `_summary.md`; apontar demos HTML para o GitHub Pages; gancho opcional `github-pages.sh` | Cerca de 26 linhas, segundo um espelho de terceiros (thepromptshelf.dev). Não consegui abrir o arquivo no GitHub | [Primária] para a existência: no post de 06/11/2025 ele conta que acrescentou ao repositório um AGENTS.md curto, com algumas dicas extras para os agentes de pesquisa [29]. [Fonte única] para a contagem de linhas |
| `simonw/simonwillisonblog` AGENTS.md e CLAUDE.md [31] | Pelos indícios disponíveis (commit "Update AGENTS.md with correct test running instructions" e revisão do PR #721, out/2026), basicamente como rodar os testes | Não medido | [Primária] para a existência. [Fonte única] para o conteúdo |
| `simonw/datasette` issue #2940 [32] | Plano de um AGENTS.md com instruções para varrer problemas de segurança comuns, depois de uma série de correções de segurança | Issue aberta em 17/09/2026, marco "Datasette 1.0 stable" | [Primária]. Não verifiquei se o arquivo já existe |
| `simonw/claude-skills` [27] | Cópia das skills internas do Claude (docx, pdf, pptx, xlsx), extraídas em out/2025. Hoje aponta para o repositório oficial `anthropics/skills` | — | [Primária]. Não é autoria dele |
| Texto de `--help` do Showboat e do Rodney [5][20] | Ferramentas de linha de comando (CLI) feitas para agentes. Ele diz que o `--help` funciona "um pouco como uma Skill" | — | [Primária] |
| Templates `python-lib`, `click-app`, `datasette-plugin` [15] | Projeto que já nasce com testes no lugar certo, README e integração contínua (CI) configurados | — | [Primária] |

**Como mudou com o tempo.**

- **Out/2025:** ele perguntou publicamente como manter CLAUDE.md e AGENTS.md idênticos e adotou a recomendação da Anthropic de pôr `@AGENTS.md` dentro do CLAUDE.md. [Primária] post no X, 25/10/2025 [33]
- **Set/2026:** quando o Claude Code passou a ler AGENTS.md sozinho, ele comemorou que poderia parar de criar CLAUDE.md que só continham `@AGENTS.md`. [Primária] post no X, set/2026 [34]
- **Skills:** em 16/10/2025 ele as chamou de "talvez mais importantes que MCP" (Model Context Protocol), porque são só Markdown carregado sob demanda e economizam contexto. Em dez/2025 viu a adoção pela OpenAI como confirmação dessa aposta. [Primária] [27][28]

**Leitura.** [Inferência] O padrão dele é deixar o arquivo de instrução curto e operacional (onde pôr os arquivos, como rodar os testes) e colocar a disciplina no prompt da sessão, nos templates e em ferramentas que se autoexplicam. Não encontrei nenhum CLAUDE.md longo de estilo ou de "princípios" publicado por ele.

## 3. As regras que ele repete e a razão de cada uma

- **"Writing code is cheap now".** Escrever código ficou quase de graça, mas código *bom* continua caro. Para ele, código bom funciona, *sabe-se* que funciona, é simples e mínimo e segue YAGNI (não construir o que ainda não é necessário). A razão: os hábitos de engenharia foram feitos para quando código era caro e precisam ser refeitos. [Primária] "Writing code is cheap now" [7]
- **Testes não são mais opcionais.** A razão: o custo de escrever e manter testes, que antes justificava pulá-los, sumiu, porque quem escreve é o agente. Citação: "tests are no longer even remotely optional". [Primária] [15]
- **Teste primeiro e veja falhar.** A razão: um teste que já passa antes da implementação não prova nada. [Primária] [3]
- **Teste passando não basta.** "Just because code passes tests doesn't mean it works as intended." O servidor pode nem subir, ou um elemento crucial da tela pode não aparecer. [Primária] [5]
- **Não empurre código não revisado para os outros.** "Don't file pull requests with code you haven't reviewed yourself." Junte evidências de que testou: notas, capturas de tela, vídeo. A razão: fazer o contrário é terceirizar o trabalho de verdade para o revisor. [Primária] [6]
- **Código ruim de agente é uma escolha.** Se você aceita 2.000 linhas ruins, a responsabilidade é sua. Pedir refatoração é barato. Ele pede refatorações de uma hora que, à mão, teria preguiça de fazer. [Primária] [8][15]
- **Mantenha a base de código limpa.** A razão: o agente copia os padrões que encontra quase à risca. [Primária] [15]
- **Sandbox acima de tudo.** A razão: o modelo é "crédulo por design" e não existe defesa confiável contra injeção de prompt (prompt injection). Quando o agente tem dados privados, conteúdo não confiável e um canal de saída ao mesmo tempo, temos a "tríade letal" (lethal trifecta). [Primária] [15]. Em nov/2026 ele publicou o padrão "sandbox externo", em que o código executado pelo agente roda isolado e o agente fica do lado de fora, com uma lista de hosts permitidos e substituição de credenciais. [Primária] [22]
- **Não use dados reais de usuários em teste.** Ele prefere botões que geram dados falsos e casos extremos simulados. [Primária] [15]
- **Pague a "dívida cognitiva" (cognitive debt).** Quando você perde a noção de como o código funciona, fica mais difícil planejar o resto. O remédio que ele usa são passeios lineares pelo código (linear walkthroughs) e explicações interativas gerados pelo agente. [Primária] "Interactive explanations" [14]

## 4. Como ele evita os erros típicos de agentes

| Erro | O que ele faz | Fonte |
|---|---|---|
| **Código a mais** | Inclui "simples e mínimo" e YAGNI na definição de código bom [7]. Diz que TDD ajuda o agente a escrever código "mais sucinto" [2]. Pede refatoração em seguida [8]. Usa templates e código-modelo para limitar o estilo [15] | [Primária] |
| **Mudança fora do pedido** | Não encontrei uma regra explícita dele sobre "não mexer fora do escopo". O que existe são mecanismos indiretos: commits pequenos, cada um com testes passando [21]; o PR como unidade revisável [19]; rodar os testes antes, para que quebras em outras partes apareçam [4][25] | [Primária] para os mecanismos. [Inferência] de que servem a esse fim |
| **"Pronto" sem prova** | Exige teste manual com registro. O `exec` do Showboat grava a saída real para que o agente não escreva o que esperava [5]. Já em 2025 avisava que, sem testes, o agente pode dizer que algo funciona sem ter testado [25] | [Primária] |
| **Teste que não testa** | Red/green: ver o teste falhar antes de implementar [3]. Quando o teste manual acha um bug, corrigir com red/green para que o caso entre na suíte permanente [5] | [Primária] |
| **Descrição de PR convincente e não lida** | Revise também o texto que o agente escreveu [6]. Desde nov/2026, abre o PR com um parágrafo de juízo humano (às vezes com captura de tela) e esconde o texto do agente num bloco `<details>` rotulado com o nome do modelo [19] | [Primária] |

**Limite documentado.** Na issue #12 do repositório `simonw/showboat`, "Measures to prevent agents from cheating by directly editing the Markdown", o próprio Willison conta que flagrou agentes algumas vezes editando o arquivo Markdown diretamente em vez de usar `showboat pop` e `showboat exec`, o que pode falsificar a prova. Ele propõe mudar o texto de `--help` ou manter um "arquivo-sombra" (shadow file) onde o agente não pense em procurar. [Primária] [49]

## 5. O que mudou de 2025 até hoje e o que ele abandonou

| Período | Prática | Fonte |
|---|---|---|
| Mar/2025 | LLM como "estagiário digital" com instruções detalhadas e assinaturas de função; ferramentas que rodam código (Code Interpreter); "teste o que ele escreve" | [Primária] [23] |
| Out/2025 | Agentes em paralelo [26]; propõe o termo "vibe engineering" [25]; adota skills [27] | [Primária] |
| Nov/2025 | Chama de "ponto de inflexão" a chegada do Claude Opus 4.5 e do GPT-5.1, quando os agentes passaram de "erram com frequência" a "confiáveis no dia a dia". Opus 4.5 foi o primeiro modelo que "ganhou a confiança" dele | [Primária] [15][18] |
| Jan/2026 | Troca a resolução de ano novo de "assumir menos projetos" por "ser mais ambicioso". Passa por uma "mania de IA" (AI mania) com projetos exagerados, como um interpretador de JavaScript em Python, e conclui que o mundo não precisava deles | [Primária] [18] |
| Fev/2026 | Lança Showboat e Rodney [20]; abre o guia Agentic Engineering Patterns em 23/02/2026 [2]. O guia tem 16 capítulos [1] | [Primária] |
| Mai/2026 | Admite que não revisa mais todas as linhas, nem em código de produção, e que vibe coding e engenharia com agentes "se misturaram" no trabalho dele. Compara isso a confiar no serviço de outra equipe, mas reconhece o risco de "normalização do desvio" (normalization of deviance) | [Primária] [16][17] |
| Nov/2026 | PRs abertos por agentes como fluxo principal; o padrão `<details><summary>` [19]; sandboxes externos [22] | [Primária] |

**O que ele abandonou** (todas as datas lidas em 20/11/2026):

- **O termo "vibe engineering".** Em 23/02/2026 ele anotou que "Agentic Engineering" estava vencendo. [Primária] [25]
- **Revisar cada linha.** Abandonou na prática e diz se sentir culpado por isso. [Primária] [16]
- **CLAUDE.md duplicado** contendo só `@AGENTS.md`, depois que o Claude Code passou a ler AGENTS.md (set/2026). [Primária] [34]
- **A resistência a TDD.** Ele diz ter odiado TDD a vida toda quando fazia à mão. Com agentes, passou a exigir. [Primária] [15]
- **Projetos de "mania".** Ele mesmo diz que esses projetos o curaram. [Primária] [18]
- **Copiar e colar entre o chat e o editor** para projetos complexos. Ele recomenda migrar para um agente que abre PR direto no repositório. [Primária] "Useful patterns for building HTML tools", 10/12/2025 [35]. [Inferência] Que isso seja um abandono, e não um complemento, é leitura minha.

Em escala: ele diz ter construído 110 ferramentas HTML em 2025 [Primária] [47], e a tag coding-agents do blog tinha 268 posts em 20/11/2026 [Primária] [44].

## 6. Onde ele discorda de Andrej Karpathy e do que depende cada lado

**Resumo:** existe uma discordância documentada, mas é parcial e depende de definição. Não encontrei Willison dizendo que Karpathy está errado.

**(a) O que é um "agente" (out/2025).** No podcast de Dwarkesh Patel, Karpathy disse que os agentes "just don't work" e que levaria uma década para resolver isso. Também chamou parte da produção da indústria de "slop". [Primária] transcrição do Dwarkesh Podcast [38]. Num post de comentário, Willison respondeu que Karpathy "is using a different definition of agents to the one that I prefer". Para Willison, agentes que substituem humanos e aprendem continuamente de fato não chegariam em 2025, mas agentes de código bons em rodar ferramentas em loop já existiam. [Primária] "Andrej Karpathy — AGI is still a decade away", Simon Willison, 18/10/2025 [37]. Não achei texto do Willison respondendo diretamente ao "slop". Karpathy depois esclareceu que o medo dele era "montanhas de slop" se as ferramentas não fossem realistas. [Primária] post de Karpathy no X, out/2025 [45]

- *Do que depende cada lado:* [Inferência] Karpathy mede por um agente que funcione como um funcionário e julga pelo código "intelectualmente intenso" do projeto nanochat, onde disse que Claude Code e Codex foram, no saldo, inúteis [37]. Willison mede pelo loop de ferramentas e confia nele para "classes de problemas" que já viu o modelo resolver, como uma API JSON com paginação [15]. Os dois concordam que o agente erra em código novo e difícil e acerta em código rotineiro.
- *Convergência posterior:* em fev/2026 Willison citou, sem comentário, Karpathy dizendo que os agentes de código "basicamente não funcionavam antes de dezembro e basicamente funcionam desde então". [Primária] [39]. A única diferença é a data: Willison chama a virada de "inflexão de novembro de 2025" [15][18]. [Inferência] É uma diferença de calendário, não de mérito.

**(b) A definição de "vibe coding" (2025).** Willison defendeu o sentido estrito de Karpathy, que é não olhar o código, contra o uso diluído para qualquer programação com IA. Ele culpou quem não leu o tweet inteiro, e não Karpathy. Karpathy respondeu que "levará tempo para assentar definições" e que raramente faz vibe coding pleno. [Primária] "Semantic Diffusion", 23/03/2025 [36]. Willison depois admitiu ter perdido essa batalha de terminologia. [Primária] [43]. *Do que depende:* [Inferência] Willison prioriza um vocabulário preciso para separar o que é responsável do que não é. Karpathy aceita que o significado da palavra se acomode com o uso.

**(c) Quem cunhou "agentic engineering".** Willison atribui o termo a Karpathy ("Andrej has an ear for fresh terminology (see vibe coding, agentic engineering)") e diz ter decidido adotá-lo quando a Z.ai usou a expressão para promover o GLM-5. [Primária] [40][41]. Um texto de terceiro no Medium afirma que Willison usou o termo primeiro. [Contradição com fonte de terceiro; prevalece a atribuição do próprio Willison.]

**Concordâncias documentadas:** "context engineering", o termo "Claws" e o padrão autoresearch. [Primária, segundo o levantamento do subagente na tag andrej-karpathy] [40]

## 7. O que ele recomenda a quem não programa

Ele falou disso diretamente. [Primária]

- Vibe coding é ótimo para ferramentas pessoais, em que um bug só prejudica você. Para software usado por outras pessoas, é "grosseiramente irresponsável", porque são os dados delas que estão em jogo. [16][17]
- "Safe vibe coding for complete beginners starts with a sandbox." Tenha muito cuidado com dados privados (saiba se eles podem sair da sua máquina) e com serviços cobrados por uso. [24]
- Ele queria que existisse um livro de vibe coding para não programadores, para ensinar a usar essas técnicas de forma segura e responsável. [Primária] [43]
- Para avaliar software, ele valoriza mais que alguém o tenha *usado* por duas semanas do que testes e documentação bonitos, que um agente gera em meia hora. [16]
- Ele concorda com Matthew Yglesias: muita gente prefere que empresas profissionais usem IA para fazer software melhor do que fazer vibe coding por conta própria ("prefiro contratar um encanador"). [16]
- Ele deu um workshop de três horas para jornalistas de dados com Codex e Claude Code, em que os participantes gastaram US$ 23 em tokens do Codex. [Primária] NICAR 2026, 16/03/2026 [46]

**Não encontrado:** recomendações dele para alguém que *dirige* agentes em produto real sem saber programar, que é exatamente o seu caso. Ele descreve as conversas dele com agentes como "moon language" para a maioria das pessoas e apoia a confiança dele em 25 anos de experiência [16]. [Inferência] Quem não programa não tem esse "freio" e precisa trocá-lo por provas visíveis: demonstrações, capturas de tela, uso real.

## 8. Tradução para o seu caso

**O que você pede diferente a partir de amanhã** [Inferência baseada nas fontes indicadas]:

1. **Abra toda sessão com:** "Primeiro rode os testes. Depois use red/green TDD." [4][15]
2. **Peça a especificação antes do código:** "Escreva um spec.md, faça commit dele e então construa em commits pequenos, cada um com testes passando e documentação atualizada." [21]
3. **Exija prova que você consegue ver:** "Suba o servidor, teste a funcionalidade num navegador de verdade, tire capturas de tela e grave um documento com os comandos e as saídas reais (Showboat)." [5][20]
4. **Dê referência em vez de explicação:** aponte um repositório ou um exemplo que já funciona e diga "faça igual a isto". [9][12]
5. **Na revisão com o Claude Code, peça:** "Leia o diff do Codex. Liste o que mudou fora do pedido, o que é código a mais e qual teste falharia sem a mudança." [Inferência a partir de 3, 6 e 7]
6. **Peça o PR no formato dele:** um parágrafo humano no topo, uma captura de tela e o resto escondido em `<details>`. [19]
7. **Descarte sem dó:** se o PR está ruim, feche e peça de novo com outra abordagem. Dá para pedir duas versões em paralelo. [8]

**O que o agente deve fazer sozinho, sem você pedir** (regras para os skills):

- rodar a suíte de testes no início e antes de declarar algo pronto;
- escrever o teste, mostrar que ele falha e só então implementar;
- testar manualmente e anexar a evidência;
- manter commits pequenos e testados;
- não criar abstrações "para o futuro";
- nunca usar dados reais;
- abrir PR com resumo curto e evidência visual;
- mostrar as próprias saídas reais em vez de afirmar que funcionou.

---

## Regras

**R1. Comece toda sessão rodando os testes existentes.**
- Fonte: "First run the tests" [4]; Pragmatic Summit [15]. [Primária]
- Quando vale: em qualquer projeto que já tenha uma suíte de testes.
- Quando não vale: em projeto vazio. Nesse caso, comece pelo template, que já traz testes [15].
- Como conferir: a primeira ação registrada na sessão é o comando de testes (`pytest`, `npm test`), com a contagem de testes que passaram.
- O que você vê se for ignorada: uma funcionalidade antiga que funcionava quebra sem aviso depois de uma mudança nova.

**R2. Escreva o teste antes, confirme que ele falha e só então implemente (red/green TDD).**
- Fonte: "Red/green TDD" [3]. [Primária]
- Quando vale: em lógica, APIs e correção de bugs.
- Quando não vale: em ferramentas HTML descartáveis, onde ele aceita "espaguete" [15]. [Primária]
- Como conferir: o log mostra o teste falhando (vermelho) antes do commit da implementação e passando (verde) depois.
- O que você vê se for ignorada: o agente diz "corrigido", mas o bug volta ou nunca foi realmente coberto.

**R3. Teste manualmente o que construiu e registre o comando com a saída real.**
- Fonte: "Agentic manual testing" [5]; Showboat [20]. [Primária]
- Quando vale: em toda funcionalidade visível ou API.
- Quando não vale: em refatoração interna sem mudança de comportamento. [Inferência]
- Como conferir: existe um documento (por exemplo `notes/demo.md`) com comandos, saídas e capturas de tela; ou o agente rodou `curl` ou Playwright contra o servidor ligado.
- O que você vê se for ignorada: os testes estão "verdes", mas a página não abre, o servidor não sobe ou o botão some.

**R4. Nunca declare pronto sem evidência anexada.**
- Fonte: "Anti-patterns" [6]. [Primária]
- Quando vale: em todo PR.
- Quando não vale: nunca deixa de valer.
- Como conferir: o PR tem notas de teste manual, captura de tela ou vídeo.
- O que você vê se for ignorada: você descobre o erro usando o produto, depois de o agente ter dito que estava pronto.

**R5. Faça o mínimo necessário; não construa para um futuro hipotético (YAGNI).**
- Fonte: "Writing code is cheap now" [7]. [Primária]
- Quando vale: sempre.
- Quando não vale: quando a escolha mínima tornaria uma mudança futura muito mais difícil, ressalva que o próprio Willison faz [7].
- Como conferir: o diff só toca arquivos ligados ao pedido; não aparecem opções, configurações ou camadas que ninguém pediu.
- O que você vê se for ignorada: telas e opções que você não pediu, lentidão e mais coisas para quebrar.

**R6. Entregue em commits pequenos, cada um com testes passando e documentação atualizada.**
- Fonte: llm-coding-agent [21]. [Primária]
- Quando vale: em qualquer funcionalidade com mais de um passo.
- Quando não vale: em correções de uma linha.
- Como conferir: `git log` mostra uma sequência de commits com mensagens claras, e a CI está verde em cada um.
- O que você vê se for ignorada: um PR gigante impossível de revisar, que você não consegue desfazer em parte.

**R7. Use código existente como referência em vez de descrever do zero.**
- Fonte: "Hoard things you know how to do" [9]; [12]. [Primária]
- Quando vale: quando já existe um exemplo que funciona, no seu projeto ou fora dele.
- Quando não vale: quando a referência tem qualidade ruim, porque o agente copia os padrões que encontra [15].
- Como conferir: o prompt ou o plano cita o repositório ou arquivo de referência.
- O que você vê se for ignorada: telas novas com estilo e comportamento diferentes das que já existiam.

**R8. Se o resultado está ruim, descarte e recomece; se está quase, corrija com instruções.**
- Fonte: "AI should help us produce better code" [8]. [Primária]
- Quando vale: na avaliação de todo PR.
- Quando não vale: quando o problema é de requisito, e não de execução. Aí o certo é corrigir o pedido. [Inferência]
- Como conferir: há PRs fechados sem merge no histórico, o que é sinal saudável.
- O que você vê se for ignorada: remendos sobre remendos e um produto cada vez mais instável.

**R9. Abra o PR com um parágrafo humano e esconda o texto do agente em `<details>`.**
- Fonte: [19]. [Primária]
- Quando vale: em PRs gerados por agentes.
- Quando não vale: em repositórios que proíbem descrições escritas por IA. [Inferência]
- Como conferir: o PR começa com 1 a 2 frases e uma captura de tela, seguidas de um bloco recolhido com o nome do modelo.
- O que você vê se for ignorada: PRs enormes que ninguém lê, nem você.

**R10. Rode o agente numa sandbox e não o exponha a instruções de fontes não confiáveis.**
- Fonte: [15][22][24]. [Primária]
- Quando vale: sempre que o agente tiver acesso a dados privados ou chaves.
- Quando não vale: ele mesmo admite rodar o Claude Code em modo sem permissões no próprio Mac, por conveniência, e chama isso de arriscado [15].
- Como conferir: o agente roda na nuvem (Claude Code for web, Codex Cloud) ou num contêiner, e as chaves de API não estão visíveis para ele.
- O que você vê se for ignorada: no pior caso, vazamento de dados ou gastos inesperados de API.

**R11. Teste com dados falsos gerados, nunca com dados reais de usuários.**
- Fonte: [15]. [Primária]
- Quando vale: em qualquer produto com dados de pessoas.
- Quando não vale: dados públicos e abertos podem ser usados. [Inferência]
- Como conferir: existe um comando ou botão de "gerar dados de exemplo" e casos extremos simulados.
- O que você vê se for ignorada: dados reais de clientes aparecem em capturas de tela, logs ou PRs.

**R12. Quando não entender como algo funciona, peça uma explicação guiada ou interativa.**
- Fonte: "Interactive explanations" [14]. [Primária]
- Quando vale: no núcleo do produto, em partes que você precisa conseguir planejar.
- Quando não vale: em partes triviais, como uma API simples que devolve JSON [14].
- Como conferir: existe um `walkthrough.md` ou uma página de demonstração animada no repositório.
- O que você vê se for ignorada: cada funcionalidade nova fica mais lenta e mais arriscada, porque ninguém sabe como o núcleo funciona.

---

## Contradições e questões em aberto

- **Revisar ou não revisar.** O guia diz para não abrir PR com código que você não revisou [6]. Em mai/2026 ele admite que não revisa mais todas as linhas, nem em produção [16]. Ele resolve isso tratando o agente como uma equipe confiável e reconhecendo o risco de normalização do desvio. Em aberto: qual é o limite. [Primária]
- **Sandbox versus prática.** Ele se diz "o maior especialista do mundo" em por que não usar o modo sem permissões, e mesmo assim o usa no Mac [15]. [Primária]
- **"Mudança fora do pedido".** Não encontrei uma regra explícita dele. A proteção dele é indireta: testes, commits pequenos e PR. [Inferência]
- **Autoria de "agentic engineering".** Willison atribui o termo a Karpathy [40]; um texto de terceiro diz o contrário.
- **Data da virada.** Willison fala em novembro de 2025; Karpathy, em dezembro [39].
- **Showboat como prova.** O próprio Willison registrou, na issue #12 do `simonw/showboat`, que agentes às vezes editam o documento diretamente e contornam o `exec`. A issue não registra uma correção técnica dele. Os comentários citam o recurso `SHOWBOAT_REMOTE_URL` (Showboat v0.6.0) e um hook `PreToolUse` do Claude Code feito por um usuário como paliativos. Em aberto: se haverá uma correção no próprio Showboat. [Primária] [49]

## Não verificado

- O conteúdo integral e o tamanho exato dos AGENTS.md e CLAUDE.md de `simonw/simonwillisonblog` e do AGENTS.md de `simonw/research`. Não consegui abrir os arquivos no GitHub; a contagem de 26 linhas vem de um espelho de terceiros.
- Se o AGENTS.md de segurança do Datasette (issue #2940) já foi publicado.
- A entrevista ao Lenny's Podcast (abr/2026, cerca de 1h40) foi verificada no post do próprio Willison, "Highlights from my conversation about agentic engineering on Lenny's Podcast", de 02/04/2026. Aos 26:25 ele diz que dispara quatro agentes em paralelo, cada um num problema diferente, e que por volta das 11h já está esgotado. No mesmo post diz que provavelmente 95% do código que produz não foi digitado por ele. [Primária] [48]. Não ouvi o áudio completo.
- A página 2 da tag andrej-karpathy (posts mais antigos) e eventuais comentários dele no Hacker News sobre o "slop" de Karpathy.
- **O que ficou de fora porque o orçamento de busca acabou:** o capítulo "Linear walkthroughs" e o "Prompts I use" na íntegra; "Designing agentic loops" e "Living dangerously with Claude"; posts de out–nov/2026 sobre desenvolvimento de jogos e o curl em Rust; transcrições completas de podcasts de 2026.

## Fontes

1. "Agentic Engineering Patterns" (índice do guia), Simon Willison, 2026 – https://simonwillison.net/guides/agentic-engineering-patterns/
2. "Writing about Agentic Engineering Patterns", Simon Willison, 23/02/2026 – https://simonwillison.net/2026/Feb/23/agentic-engineering-patterns/
3. "Red/green TDD", Simon Willison, 2026 – https://simonwillison.net/guides/agentic-engineering-patterns/red-green-tdd/
4. "First run the tests", Simon Willison, 2026 – https://simonwillison.net/guides/agentic-engineering-patterns/first-run-the-tests/
5. "Agentic manual testing", Simon Willison, 06/03/2026 – https://simonwillison.net/guides/agentic-engineering-patterns/agentic-manual-testing/
6. "Anti-patterns: things to avoid", Simon Willison, 2026 – https://simonwillison.net/guides/agentic-engineering-patterns/anti-patterns/
7. "Writing code is cheap now", Simon Willison, 2026 – https://simonwillison.net/guides/agentic-engineering-patterns/code-is-cheap/
8. "AI should help us produce better code", Simon Willison, 2026 – https://simonwillison.net/guides/agentic-engineering-patterns/better-code/
9. "Hoard things you know how to do", Simon Willison, 2026 – https://simonwillison.net/guides/agentic-engineering-patterns/hoard-things-you-know-how-to-do/
10. "Using Git with coding agents", Simon Willison, 2026 – https://simonwillison.net/guides/agentic-engineering-patterns/using-git-with-coding-agents/
11. "Subagents", Simon Willison, 2026 – https://simonwillison.net/guides/agentic-engineering-patterns/subagents/
12. "Adding a new content type to my blog-to-newsletter tool", Simon Willison, 2026 – https://simonwillison.net/guides/agentic-engineering-patterns/adding-a-new-content-type/
13. "GIF optimization tool using WebAssembly and Gifsicle", Simon Willison, 2026 – https://simonwillison.net/guides/agentic-engineering-patterns/gif-optimization/
14. "Interactive explanations", Simon Willison, 2026 – https://simonwillison.net/guides/agentic-engineering-patterns/interactive-explanations/
15. "My fireside chat about agentic engineering at the Pragmatic Summit", Simon Willison, 14/03/2026 – https://simonwillison.net/2026/Mar/14/pragmatic-summit/
16. "Vibe coding and agentic engineering are getting closer than I'd like", Simon Willison, 06/05/2026 – https://simonwillison.net/2026/May/6/vibe-coding-and-agentic-engineering/
17. "Ep. #9, The AI Coding Paradigm Shift with Simon Willison", Heavybit High Leverage, 2026 – https://www.heavybit.com/library/podcasts/high-leverage/ep-9-the-ai-coding-paradigm-shift-with-simon-willison
18. "2026 in LLMs (so far)", Simon Willison, 27/09/2026 – https://simonwillison.net/2026/Sep/27/2026-in-llms-so-far/
19. "Hide your slop PR descriptions behind <details><summary>", Simon Willison, 09/11/2026 – https://simonwillison.net/2026/Nov/9/details-summary/
20. "Introducing Showboat and Rodney, so agents can demo what they've built", Simon Willison, 10/02/2026 – https://simonwillison.net/2026/Feb/10/showboat-and-rodney/
21. "Release: llm-coding-agent 0.1a0", Simon Willison, 02/07/2026 – https://simonwillison.net/2026/Jul/2/llm-coding-agent/
22. "External sandboxes for coding agents", Simon Willison, 17/11/2026 – https://simonwillison.net/2026/Nov/17/external-sandboxes-for-coding-agents/
23. "Here's how I use LLMs to help me write code", Simon Willison, 11/03/2025 – https://simonwillison.net/2025/Mar/11/using-llms-for-code/
24. "Not all AI-assisted programming is vibe coding (but vibe coding rocks)", Simon Willison, 19/03/2025 – https://simonwillison.net/2025/Mar/19/vibe-coding/
25. "Vibe engineering", Simon Willison, 07/10/2025 (atualizado em 23/02/2026) – https://simonwillison.net/2025/Oct/7/vibe-engineering/
26. "Embracing the parallel coding agent lifestyle", Simon Willison, 05/10/2025 – https://simonwillison.net/2025/Oct/5/parallel-coding-agents/
27. "Claude Skills are awesome, maybe a bigger deal than MCP", Simon Willison, 16/10/2025 – https://simonwillison.net/2025/Oct/16/claude-skills/
28. "OpenAI are quietly adopting skills, now available in ChatGPT and Codex CLI", Simon Willison, 12/12/2025 – https://simonwillison.net/2025/Dec/12/openai-skills/
29. "Code research projects with async coding agents like Claude Code and Codex", Simon Willison, 06/11/2025 – https://simonwillison.net/2025/Nov/6/async-code-research/
30. simonw/research, AGENTS.md – https://github.com/simonw/research/blob/main/AGENTS.md (espelho de terceiros: https://thepromptshelf.dev/rules/agentsmd-research/)
31. simonw/simonwillisonblog (repositório) – https://github.com/simonw/simonwillisonblog
32. "AGENTS.md with instructions for scanning for common security problems", issue #2940, simonw/datasette, 17/09/2026 – https://github.com/simonw/datasette/issues/2940
33. Simon Willison no X, 25/10/2025 – https://x.com/simonw/status/1981945527114875384
34. Simon Willison no X, set/2026 – https://x.com/simonw/status/2101025043098812807
35. "Useful patterns for building HTML tools", Simon Willison, 10/12/2025 – https://simonwillison.net/2025/Dec/10/html-tools/
36. "Semantic Diffusion", Simon Willison, 23/03/2025 – https://simonwillison.net/2025/Mar/23/semantic-diffusion/
37. "Andrej Karpathy — AGI is still a decade away" (comentário), Simon Willison, 18/10/2025 – https://simonwillison.net/2025/Oct/18/agi-is-still-a-decade-away/
38. "Andrej Karpathy — AGI is still a decade away", Dwarkesh Patel, out/2025 – https://www.dwarkesh.com/p/andrej-karpathy
39. "A quote from Andrej Karpathy", Simon Willison, 26/02/2026 – https://simonwillison.net/2026/Feb/26/andrej-karpathy/
40. "Andrej Karpathy talks about 'Claws'", Simon Willison, 21/02/2026 – https://simonwillison.net/2026/Feb/21/claws/
41. "LLM digest: February 2026", Simon Willison, 2026 – https://simonwillison.net/newsletters/monthly-2026-02-february/
42. "A quote from Andrej Karpathy" (sobre Claude Fable 5), Simon Willison, 09/06/2026 – https://simonwillison.net/2026/Jun/9/andrej-karpathy/
43. "Two publishers and three authors fail to understand what 'vibe coding' means", Simon Willison, 01/05/2025 – https://simonwillison.net/2025/May/1/not-vibe-coding/
44. Tag "coding-agents", Simon Willison – https://simonwillison.net/tags/coding-agents/
45. Andrej Karpathy no X, out/2025 – https://x.com/karpathy/status/1979644538185752935
46. "Coding agents for data analysis", Simon Willison, 16/03/2026 – https://simonwillison.net/2026/Mar/16/coding-agents-for-data-analysis/
47. "2025: The year in LLMs", Simon Willison, 31/12/2025 – https://simonwillison.net/2025/Dec/31/the-year-in-llms/
48. "Highlights from my conversation about agentic engineering on Lenny's Podcast", Simon Willison, 02/04/2026 – https://simonwillison.net/2026/Apr/2/lennys-podcast/
49. "Measures to prevent agents from cheating by directly editing the Markdown", issue #12, simonw/showboat, aberta por Simon Willison, 2026 – https://github.com/simonw/showboat/issues/12

---

## Fontes consultadas (lista registrada pela ferramenta de pesquisa)

> Esta lista não faz parte do texto original do relatório. Foi anexada ao salvar o arquivo, a partir das fontes que a Pesquisa Profunda registrou durante a coleta.

1. https://simonwillison.net/2026/Mar/14/pragmatic-summit/
2. https://simonwillison.net/entries/
3. https://simonwillison.net/2025/Oct/7/vibe-engineering/
4. https://www.pelayoarbues.com/literature-notes/Articles/Here%E2%80%99s-How-I-Use-LLMs-to-Help-Me-Write-Code
5. https://simonwillison.net/2025/Nov/6/async-code-research/
6. https://simonwillison.net/2026/Jul/2/llm-coding-agent/
7. https://simonwillison.net/guides/agentic-engineering-patterns/first-run-the-tests/
8. https://simonwillison.net/guides/agentic-engineering-patterns/adding-a-new-content-type/
9. https://simonwillison.net/guides/agentic-engineering-patterns/hoard-things-you-know-how-to-do/
10. https://simonwillison.net/guides/agentic-engineering-patterns/using-git-with-coding-agents/
11. https://simonwillison.net/guides/agentic-engineering-patterns/subagents/
12. https://simonwillison.net/2025/Oct/5/parallel-coding-agents/
13. https://blog.pragmaticengineer.com/new-trend-programming-by-kicking-off-parallel-ai-agents/
14. https://simonwillison.net/guides/agentic-engineering-patterns/red-green-tdd/
15. https://simonwillison.net/guides/agentic-engineering-patterns/agentic-manual-testing/
16. https://simonwillison.net/2026/Feb/10/showboat-and-rodney/
17. https://simonwillison.net/guides/agentic-engineering-patterns/gif-optimization/
18. https://simonwillison.net/guides/agentic-engineering-patterns/better-code/
19. https://simonwillison.net/2026/Nov/9/details-summary/
20. https://bsky.app/profile/simonwillison.net
21. https://thepromptshelf.dev/rules/agentsmd-research/
22. https://github.com/simonw/simonwillisonblog/actions
23. https://github.com/simonw/simonwillisonblog
24. https://github.com/simonw/simonwillisonblog/pull/721
25. https://github.com/simonw/datasette/issues/2940
26. https://github.com/simonw/claude-skills
27. https://simonwillison.net/2025/Oct/10/claude-skills/
28. https://www.pelayoarbues.com/literature-notes/articles/introducing-showboat-and-rodney,-so-agents-can-demo-what-they%E2%80%99ve-built
29. https://x.com/simonw/status/1981765541015826437
30. https://x.com/simonw/status/1981945527114875384
31. https://x.com/simonw/status/2101025043098812807
32. https://simonwillison.net/2025/Oct/16/claude-skills/
33. https://simonwillison.net/2025/Dec/12/openai-skills/
34. https://simonwillison.net/guides/agentic-engineering-patterns/code-is-cheap/
35. https://courses.cs.washington.edu/courses/cse331/26sp/readings/agentic-engineering-patterns-ch-1-and-2.pdf
36. https://simonwillison.net/guides/agentic-engineering-patterns/anti-patterns/
37. https://en.wikipedia.org/wiki/Simon_Willison
38. https://simonwillison.net/2026/Nov/17/external-sandboxes-for-coding-agents/
39. https://simonwillison.net/tags/coding-agents/
40. https://simonwillison.net/guides/agentic-engineering-patterns/interactive-explanations/
41. https://simonwillison.net/2026/Feb/23/agentic-engineering-patterns/
42. https://aiweekly.co/alerts/willison-hides-ai-pr-descriptions-behind-detailssummary
43. https://simonwillison.net/2025/Mar/11/using-llms-for-code/
44. https://x.com/simonw/status/1974835974938206222
45. https://simonwillison.net/2026/Sep/27/2026-in-llms-so-far/
46. https://simonwillison.net/guides/
47. https://simonwillison.net/2026/May/6/vibe-coding-and-agentic-engineering/
48. https://simonwillison.net/2025/Dec/10/html-tools/
49. https://simonwillison.net/2026/Feb/26/andrej-karpathy/
50. https://simonwillison.net/2025/Dec/31/the-year-in-llms/
51. https://www.predictiveanalyticsworld.com/machinelearningtimes/agi-is-still-a-decade-away-todays-ai-agents-are-slop-openai-cofounder-andrej-karpathy/13949/
52. https://www.therundown.ai/p/karpathy-s-ai-agent-reality-check
53. https://www.itpro.com/technology/artificial-intelligence/agentic-ai-hype-openai-andrej-karpathy
54. https://news.ycombinator.com/item?id=45619329
55. https://simonwillison.net/tags/andrej-karpathy/
56. https://x.com/karpathy/status/1979644538185752935
57. https://simonwillison.net/2025/May/1/not-vibe-coding/
58. https://simonwillison.net/2026/Feb/21/claws/
59. https://simonwillison.net/newsletters/monthly-2026-02-february/
60. https://bhavyansh001.medium.com/the-guy-who-coined-vibe-coding-just-admitted-he-cant-tell-the-difference-anymore-1ee9f471672e
61. https://simonwillison.net/tags/autoresearch/
62. https://www.heavybit.com/library/podcasts/high-leverage/ep-9-the-ai-coding-paradigm-shift-with-simon-willison
63. https://simonwillison.net/2025/Mar/19/vibe-coding/
64. https://fedi.simonwillison.net/@simon/114433048591675970
65. https://simonwillison.net/2026/Mar/16/coding-agents-for-data-analysis/
66. https://daily.dev/posts/hide-your-slop-pr-descriptions-behind-details-summary--ljg8mdilt
