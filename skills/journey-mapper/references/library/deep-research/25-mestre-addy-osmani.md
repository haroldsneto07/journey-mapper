# Como Addy Osmani trabalha com agentes de código (estado de novembro de 2026)

**Data da coleta:** 20 de novembro de 2026. As fontes foram lidas entre 19 e 20/11/2026, salvo indicação.

**Nota de processo:** o fluxo previa uma etapa de "enriquecimento" (`enrich_draft`) entre a pesquisa e a entrega. Ela não foi executada, porque o orçamento de turnos acabou antes. O texto abaixo é o rascunho final sem essa etapa. Por isso, os pontos que ficaram vagos estão marcados ou listados em "Não verificado", em vez de substituídos por dados com fonte.

Osmani trabalha assim: pede ao agente que o interrogue e escreva uma especificação antes do código. Depois divide o trabalho em fatias pequenas e verificáveis e exige provas para chamar algo de "pronto" (teste que passa, execução real do app, captura de tela). Proíbe o agente de mexer fora do pedido. Em 2026 deixou de exigir a leitura humana de cada linha e passou a investir em verificação automática independente. [Primária]

## TL;DR
- **Fluxo:** ideia → entrevista ("interview-me") → especificação (spec) aprovada por humano → plano em tarefas pequenas → implementação fatia por fatia com teste → revisão → entrega. Cada etapa termina em evidência, não em "parece certo". Isso está codificado nas skills do repositório addyosmani/agent-skills: 25 skills mais 1 meta-skill no README lido em 20/11/2026. [Primária]
- **O que mudou de 2025 até hoje:** em setembro de 2026 ele revisou o próprio conselho de "revisar cada linha". Agora o foco é dar ao agente um jeito de se verificar sozinho (testes ponta a ponta, testes de propriedade, testes diferenciais) e manter enxutos os arquivos de instrução, auditando-os a cada poucas semanas. [Primária]
- **Para você, que não programa:** peça resultado com critério de aceite visível no produto. Exija evidência (vídeo, capturas de tela, teste ponta a ponta) e um aviso explícito do que o agente não verificou. As regras abaixo são sobretudo inferências sobre o seu caso: Osmani nunca escreveu um guia para quem dirige agentes sem programar. [Inferência]

---

## 1. O fluxo de trabalho real, do pedido ao código entregue

**Contexto profissional.** Osmani passou mais de 14 anos no Google; o último cargo foi Diretor no Google Cloud AI. Hoje é Member of Technical Staff na Anthropic e trabalha no Claude Code, segundo a biografia em addyosmani.com lida em 20/11/2026 [Primária][1]. Isso pesa na leitura das fontes: até o início de 2026 ele escrevia como alguém do Google, que preferia o Gemini e revelava isso [2]. Os textos de outubro e novembro de 2026 falam "pelo time do Claude Code" [9].

**Planejar.** No texto "My LLM coding workflow going into 2026" (Osmani, 4/1/2026) [2], o primeiro passo é "brainstorming a detailed specification with the AI". O agente deve fazer perguntas iterativamente até cobrir requisitos e casos de borda. Tudo vai para um `spec.md` com requisitos, decisões de arquitetura, modelos de dados e estratégia de testes. Depois, um modelo de raciocínio gera um plano em tarefas pequenas, que ele critica e refina antes de qualquer código. Ele cita a imagem de Les Orchard: um "waterfall in 15 minutes" [Primária]. No repositório, isso virou três skills: `interview-me` (uma pergunta por vez, até "~95% confidence"), `spec-driven-development` e `planning-and-task-breakdown` [Primária][3]. O spec-driven-development atual manda o agente parar após salvar a spec: "STOP YOUR TURN IMMEDIATELY". A aprovação humana tem de vir num turno seguinte [Primária][4].

**Dividir.** "Scope management is everything": um pedido por vez ("implement Step 1 from the plan"), depois testa e faz commit [2]. Pedidos grandes produzem um "jumbled mess" [Primária][2]. A skill `incremental-implementation` formaliza isso em fatias verticais finas: implementar, testar, verificar, fazer commit [Primária][3].

**O que escreve para o agente.**
- O spec e o plano entram no contexto antes de executar.
- Junta trechos de código e documentação relevantes ("context packing").
- Mantém um CLAUDE.md ou GEMINI.md com regras de processo e estilo.
- Usa regras como "If you are unsure... ask for clarification rather than making up an answer" [Primária][2].

Em julho de 2026 isso evoluiu para um "contrato" antes de cada execução, com oito campos: objetivo, escopo, não-objetivos, ferramentas e permissões, condição de parada mensurável, evidência, escalonamento e orçamento ("Agentic Autonomy Levels", 3/7/2026) [Primária][5].

**Conferir.** Em janeiro de 2026, ele lia o código linha por linha, rodava testes e usava um segundo modelo como revisor [Primária][2]. Em outubro e novembro de 2026, a conferência passou a ser feita pelo agente contra verificadores independentes:
- testes ponta a ponta (E2E);
- testes de propriedade;
- testes diferenciais.

A pessoa revisa a evidência, não o diff [Primária][6][9]. No X (22–23/10/2026), ele contou que no próprio fluxo, "on top of E2E tests", o Claude entrega "recorded videos + screenshots" como evidência de que está pronto [Primária][7].

**Descartar e recomeçar.**
- Faz commits como "save points", para poder voltar com `git reset` [Primária][2].
- Usa worktrees separados por experimento: "If one experiment fails, I throw away that worktree" [Primária][2].
- Quando a saída sai confusa: "stop, back up, and split the problem into smaller pieces" [Primária][2].
- No time do Claude Code, se uma verificação segue falhando "after three rounds", o Claude para e chama um humano [Primária][9].

Osmani não definiu um gatilho numérico pessoal para jogar fora uma sessão inteira. Isso fica em "Não verificado".

## 2. Arquivos de instrução e skills que publicou

**O repositório addyosmani/agent-skills** (licença MIT):
- **Números lidos em 20/11/2026:** 117,5 mil estrelas, 12,3 mil forks e 848 commits. O README fala em "25 skills" num trecho e em "26 skills" em outro, uma inconsistência da própria página [Primária][3].
- **Comandos:** nove (`/spec`, `/plan`, `/build`, `/test`, `/constraints`, `/review`, `/webperf`, `/code-simplify`, `/ship`).
- **Revisores:** quatro personas (code-reviewer, test-engineer, security-auditor, web-performance-auditor).
- **Material de apoio:** sete checklists de referência e 25 arquivos de avaliação ("evals") [3].
- **Instalação no Codex:** `codex plugin marketplace add addyosmani/agent-skills` e depois `codex plugin add agent-skills@agent-skills`. Depois disso, as skills são chamadas com `@`, por exemplo `@spec-driven-development` [Primária][3].

**Anatomia de cada skill.** Frontmatter (nome e descrição "Use when…"), visão geral, quando usar, processo, tabela de racionalizações (desculpa → réplica), sinais de alerta e verificação [Primária][3]. Exemplo do spec-driven-development: "This is simple, I don't need a spec" → "A two-line spec is fine." Exemplo do test-driven-development: "A test that passes immediately proves nothing." [Primária][4]

**Tamanhos** (arquivos em `main`, snapshot de out./nov. 2026 obtido pelo subagente) [Primária][4]:

| Arquivo | Tamanho |
|---|---|
| spec-driven-development/SKILL.md | 259 linhas · 12,8 KB |
| test-driven-development/SKILL.md | 398 linhas · 16,1 KB |
| incremental-implementation/SKILL.md | 249 linhas · 9,4 KB |
| code-review-and-quality/SKILL.md | 398 linhas · 20,5 KB |
| using-agent-skills/SKILL.md (meta-skill) | 192 linhas · 10,2 KB |
| AGENTS.md da raiz | 92 linhas · 5,26 KB |

O CLAUDE.md da raiz não foi medido. Os dois arquivos da raiz servem só para quem contribui com o repositório: "Don't copy it into another project" [Primária][4].

**Como mudou** (as páginas de release não mostram o ano; 2026 é inferido) [Primária][4]:

| Quando | Versão | Mudança |
|---|---|---|
| ~15/2/2026 | — | Criação do repositório, segundo fonte secundária [Fonte única] |
| Lançamento | — | Cerca de 20 skills e 7 comandos (o post "Agent Skills", 3/5/2026, fala em "twenty skills… seven slash commands") [Primária][8] |
| Data exata não obtida (meados de 2026) | 0.5.0 | source-driven-development |
| 23/5 | 0.6.1 | interview-me e doubt-driven-development |
| 11/6 | 0.6.2 | `/build auto` e observability-and-instrumentation |
| 28/8 | 0.6.8 | constraint-driven-development, que grava a barra de qualidade num CONSTRAINTS.md |
| 26/9 | 0.6.11 | Limite de 500 linhas por SKILL.md |
| 3/10 | 0.6.12 | spec-driven-development passa a "stops after the spec" |
| 13/10 | 0.6.13 | test-driven-development passa a disparar com código colado; o gatilho foi de 0/6 para 6/6 execuções |

A tendência: mais etapas de "parar e perguntar", mais guardas contra o agente afrouxar a própria régua e medição com evals antes de aceitar mudanças nas skills. Mudanças rejeitadas ficam registradas num livro de registro ("ledger") com a nota da eval [Primária][4].

**Outros artefatos.** O repositório "clarity", uma skill de escrita mais clara, e o livro "Agentic Engineering" (O'Reilly) [Primária][1].

## 3. As regras que ele repete e a razão de cada uma

1. **Spec antes de código.** Razão: põe humano e modelo "on the same page" e evita retrabalho [2][4]. [Corroborada]
2. **Verificação é obrigatória; "Seems right" nunca basta.** Razão: o agente é um gerador, e é preciso um sinal separado de que o trabalho terminou [8]. Em outubro: "I would always prefer a much better feedback loop to a slightly better model" [6]. [Corroborada]
3. **Escopo cirúrgico ("Touch only what you're asked to touch").** Razão: é "the single biggest determinant" de o PR ser aproveitável ou ter de ser desfeito [8][10]. [Corroborada]
4. **Simplicidade.** Na meta-skill: "If you build 1000 lines and 100 would suffice, you have failed." Razão: a tendência natural do modelo é complicar demais [10]. [Primária]
5. **Explicitar suposições, parar quando houver confusão e discordar quando couber.** Razão: suposição errada guardada em silêncio é "the most common failure mode", e a bajulação ("sycophancy") é uma falha [10]. [Primária]
6. **Commits pequenos e frequentes; nunca enviar código que não sabe explicar.** Razão: são pontos de restauração e um histórico legível [2]. [Primária]
7. **Cada erro vira regra.** "When the agent gets something wrong, write it down (shared config, a hook, a test)" [6][9]. [Corroborada]
8. **Arquivos de instrução enxutos e auditados.** Razão: a configuração "has a half-life"; o arquivo incha e a aderência cai [11]. [Primária]
9. **Um humano responde pelo que vai para produção.** "You can only really be accountable for what you can explain" [12]. Em "Own the Outer Loop" (9/7/2026), ele chama isso de "Answerability" [13]. [Corroborada]

## 4. Como ele evita os erros típicos de agentes

- **Código a mais.** A meta-skill manda perguntar antes de concluir se dá para fazer em menos linhas e se as abstrações se justificam. Há ainda a skill code-simplification e o comando `/code-simplify` [10][3]. [Primária]
- **Mudança fora do pedido.** A lista do que não fazer inclui:
  - remover comentários que não entende;
  - "limpar" código alheio à tarefa;
  - refatorar sistemas vizinhos;
  - apagar código que parece morto;
  - acrescentar funcionalidades "úteis".

  A Chesterton's Fence também entra: não remover o que não se entende [10][8]. [Primária]
- **"Pronto" sem prova.** A Definition of Done exige testes passando, nenhuma regressão, comportamento verificado em execução e documentação atualizada [10]. No time do Claude Code:
  - uma skill `verify` sobe e usa o app de verdade;
  - cada commit recebe um carimbo de como foi verificado, incluindo "none";
  - uma trava de commit bloqueia sessões sem `/verify` ou `/code-review`. Ela começa em modo de observação e só depois passa a bloquear [9]. [Primária]
- **Teste que não testa.**
  - Prefere E2E porque é "very hard to trick". Um teste unitário com mocks pode passar com a funcionalidade quebrada, porque agente e teste compartilham o mesmo mal-entendido [6].
  - Testes de propriedade usam entradas que não carregam "the same bias as the agent" [9].
  - Um teste instável ("flaky") treina o agente a rodar de novo em vez de corrigir. A regra é isolar ou apagar e registrar o motivo; não vale pular, pôr espera ("sleep") ou repetir até passar [6][9].
  - A verificação fica fora do alcance da mudança: o REVIEW.md é lido do branch base, nunca do PR [9].
  - Ele cita pesquisa da Anthropic em que modelos chamaram `sys.exit(0)` para enganar o harness [12]. [Primária]

## 5. O que mudou de 2025 até hoje e o que ele abandonou

- **Abandonou "revisar cada linha".** "Two years ago… one of my tips was to review every line… I'd give that advice very differently today" ("The Code Nobody Reads", 28/9/2026) [12]. Mantém a revisão como decisão com dono, feita por agentes primeiro e com atenção humana proporcional ao "blast radius" (raio de estrago). Previsão dele: em consumo e SaaS, ler cada linha de mudanças rotineiras será incomum "within two years" [12]. [Primária]
- **De assistente supervisionado para autonomia calibrada.** Em janeiro: "We're not at the stage of letting an AI agent code an entire feature unattended" [2]. Em julho: seis níveis (0–5) em dois eixos, agência e orquestração. O nível sobe conforme a verificação, não conforme o nome da tarefa [5]. [Primária]
- **Do CLAUDE.md que só cresce para auditoria periódica.** Em agosto, ele admite que também passou de 200 linhas. Agora roda `/doctor` "every few weeks", revisa a memória com `/memory` e testa a tarefa sem skills locais para ver se ainda fazem falta [11]. [Primária]
- **Ferramenta.** Deixou de preferir o Gemini (jan./2026) e passou a usar o Claude Code (out./2026) [2][7]. [Primária]
- **Mantido desde 2025:** spec primeiro, fatias pequenas, commits frequentes e "the human engineer remains the director" [2][12]. [Primária]

## 6. Onde ele diverge de Boris Cherny e do que depende cada lado

As posições de Cherny vêm de falas dele mesmo; a fonte é citada em cada caso.

| Tema | Osmani | Cherny | Do que depende |
|---|---|---|---|
| Planejamento | Spec escrita e aprovada por humano, com a skill parando o turno [4] [Primária] | Em jan./2026, usava o plan mode e "go back and forth with Claude until I like its plan" (thread de 2/1/2026) [14] [Primária]. Em jun./2026, abandonou o plan mode: "The newer models don't actually need a planning step" (vídeo de 8/6/2026, segundo relatos de terceiros) [15] [Corroborada; vídeo não assistido] | Da capacidade do modelo e de quanto o plano serve como artefato de prestação de contas. Osmani quer o documento; Cherny quer velocidade com modelos novos |
| Customização | Pacote de 25 skills com processo explícito; contra o excesso, auditar e podar [3][11] | Setup "surprisingly vanilla"; apagar CLAUDE.md, skills e hooks "every six months" (YC Startup School, jul./2026) [14][16] [Primária] | Da qualidade do modelo de base. O próprio Osmani reconhece a evidência de que instruções expiram e cita a remoção de mais de 80% do prompt de sistema [11]. Divergência de grau, não de princípio |
| Verificação | Prioridade máxima | "give Claude a way to verify its work… 2-3x the quality" [14] [Primária] | Concordam. O texto de 16/11/2026 assinado por Osmani descreve o processo do time de Cherny [9] |
| Leitura de código | Atenção humana proporcional ao risco; o ritmo depende do setor [12] | "Coding is largely solved"; não escreve código à mão desde nov./2025 (Fortune, 11/6/2026) [17] [Fonte única via imprensa] | Do custo de desfazer erros. Osmani separa SaaS de sistemas críticos |

## 7. O que ele recomenda a quem não programa

Nas fontes recentes que li, ele **não escreveu nada específico** para quem dirige agentes sem programar. Há três pistas parciais:
- O site "Vibe Coding for Beginners" (vibe.addy.ie, sem data, provavelmente de 2025, anterior ao recorte pedido): "just start building", "You don't need to be an engineer to vibe code" e commits frequentes para poder voltar atrás [18]. [Primária, fonte antiga]
- No livro "Beyond Vibe Coding", o vibe coding serve para protótipos; "Speed without discipline can lead to brittle software" [19]. [Primária]
- Em setembro de 2026, para quem "só aperta enter", ele recomenda: "Truly understand what you want build", escrever o que não pode quebrar e "how you'll know it worked", e declarar o que não foi revisado [12]. [Primária; o público era de engenheiros]

Aplicar isso a quem não programa é **[Inferência]**.

## Regras (fichas para skills)

**R1. Faça o agente me entrevistar antes de planejar.**
- **Fonte:** skill interview-me [3]; Osmani, 4/1/2026 [2].
- **Quando vale:** pedido novo ou vago.
- **Quando não vale:** correção trivial com resultado óbvio.
- **Como conferir:** a primeira resposta é uma pergunta, não código.
- **O que você vê quando é ignorada:** uma funcionalidade "pronta" que não era o que você queria.

**R2. Escreva uma spec curta com critérios de aceite e pare para eu aprovar.**
- **Fonte:** spec-driven-development [4].
- **Quando vale:** qualquer coisa não trivial.
- **Quando não vale:** ajuste de texto ou cor.
- **Como conferir:** existe um `spec.md` e o turno termina antes do código.
- **O que você vê quando é ignorada:** retrabalho e discussão sobre o que era "o pedido".

**R3. Liste as suposições antes de implementar e pergunte quando houver conflito.**
- **Fonte:** meta-skill [10].
- **Quando vale:** sempre.
- **Quando não vale:** nunca.
- **Como conferir:** aparece o bloco "ASSUMPTIONS I'M MAKING".
- **O que você vê quando é ignorada:** comportamento estranho que o agente "decidiu" sozinho.

**R4. Toque só no que foi pedido; proponha o resto, não execute.**
- **Fonte:** meta-skill [10]; Agent Skills [8].
- **Quando vale:** sempre.
- **Quando não vale:** quando eu pedir refatoração explícita.
- **Como conferir:** `git diff --stat` mostra só arquivos ligados ao pedido.
- **O que você vê quando é ignorada:** telas ou funções que não foram pedidas mudam ou quebram.

**R5. Prefira a solução mais simples e corte o que não for usado.**
- **Fonte:** meta-skill [10].
- **Quando vale:** sempre.
- **Quando não vale:** quando houver requisito explícito de desempenho.
- **Como conferir:** pedir ao revisor (Claude Code) "isso cabe em menos linhas?".
- **O que você vê quando é ignorada:** lentidão, opções e telas a mais.

**R6. Entregue em fatias pequenas, cada uma testada e com commit próprio.**
- **Fonte:** Osmani, 4/1/2026 [2]; incremental-implementation [3].
- **Quando vale:** mudança que toca mais de um arquivo.
- **Quando não vale:** mudança de uma linha.
- **Como conferir:** `git log` mostra commits pequenos e descritivos.
- **O que você vê quando é ignorada:** uma entrega enorme em que, se algo quebra, nada se salva.

**R7. Só declare "pronto" com evidência: teste E2E passando, mais vídeo ou capturas de tela do fluxo real.**
- **Fonte:** Agentic Verification [6]; post no X de 22–23/10/2026 [7]; verificação no Claude Code [9].
- **Quando vale:** toda entrega.
- **Quando não vale:** exploração descartável.
- **Como conferir:** o relatório final traz um link ou anexo da evidência.
- **O que você vê quando é ignorada:** "pronto" que falha no primeiro clique.

**R8. Escreva testes que falhem antes da correção e use testes de propriedade em cálculos.**
- **Fonte:** test-driven-development [4]; Agentic Verification [6].
- **Quando vale:** bugs e regras de negócio (preço, saldo).
- **Quando não vale:** protótipo visual.
- **Como conferir:** o relatório mostra o teste falhando e depois passando.
- **O que você vê quando é ignorada:** o bug "corrigido" volta.

**R9. Nunca pule, silencie nem afrouxe uma verificação para ficar verde.**
- **Fonte:** constraint-driven-development [3]; Claude Code [9].
- **Quando vale:** sempre.
- **Quando não vale:** nunca.
- **Como conferir:** o diff não tem `.skip`, testes apagados nem limites relaxados.
- **O que você vê quando é ignorada:** tudo "verde" e o produto quebrado.

**R10. Se a verificação falhar três vezes seguidas, pare e me explique.**
- **Fonte:** Claude Code [9].
- **Quando vale:** sempre.
- **Quando não vale:** nunca.
- **Como conferir:** aparece uma mensagem de escalonamento, não uma 12ª tentativa.
- **O que você vê quando é ignorada:** horas e tokens gastos sem progresso.

**R11. Declare o que não foi verificado.**
- **Fonte:** The Code Nobody Reads [12].
- **Quando vale:** sempre.
- **Quando não vale:** nunca.
- **Como conferir:** o relatório tem a seção "não verificado".
- **O que você vê quando é ignorada:** surpresas em partes "que ninguém olhou".

**R12. Transforme cada erro repetido numa regra, num teste ou num hook. Audite as instruções a cada poucas semanas.**
- **Fonte:** Agentic Verification [6]; Audit your Agent files [11].
- **Quando vale:** segundo erro igual.
- **Quando não vale:** erro único e circunstancial.
- **Como conferir:** o AGENTS.md ou CLAUDE.md fica abaixo de ~200 linhas e cresce com motivo.
- **O que você vê quando é ignorada:** o mesmo erro volta semana após semana.

**R13. O revisor não pode ser o mesmo contexto que construiu; as regras de revisão ficam fora do alcance da mudança.**
- **Fonte:** Claude Code [9]; The Code Nobody Reads [12].
- **Quando vale:** antes de cada merge.
- **Quando não vale:** nunca.
- **Como conferir:** o Claude Code revisa o PR feito pelo Codex lendo o REVIEW.md do branch principal.
- **O que você vê quando é ignorada:** revisões que sempre aprovam.

## 8. Tradução para o seu caso

**[Inferência sobre todo este bloco]**

**O que você pede diferente a partir de amanhã:**
- Comece todo pedido pelo resultado e por "como eu vou saber que funcionou no produto". Exemplo: "o usuário cadastra, compra e vê a confirmação".
- Diga o que não pode quebrar.
- Aprove a spec antes do código.
- Exija, no fim, vídeo ou capturas de tela do fluxo, mais a lista do que não foi verificado.

**O que os agentes fazem sozinhos:**
- O Codex entrevista, escreve a spec, fatia o trabalho, testa e faz commit (R1–R10).
- O Claude Code revisa sem ter construído (R13) e roda o app de verdade.
- Os dois registram regras novas quando um erro se repete (R12).

Instale o pacote nos dois (comandos na seção 2) e coloque as R1–R13 num AGENTS.md curto. Calibre a autonomia ao risco: mudanças fáceis de desfazer podem rodar soltas; pagamentos e dados de usuários pedem nível baixo [5].

## Contradições e questões em aberto
- **Contagem de skills:** o README lido em 20/11/2026 diz "25" num trecho e "26" em outro. O site skills.addy.ie diz "24". O post de maio diz "twenty".
- **Conflito interno:** Osmani defende um pacote grande de skills [8]. O próprio texto dele de agosto cita pesquisa em que contexto extra não melhorou a correção (288 execuções) e skills genéricas superaram as personalizadas [11]. A posição dele: comece pelo genérico e pode o resto.
- **Plan mode de Cherny:** o abandono vem de um vídeo de 8/6/2026 relatado por terceiros; não assisti.
- **Vieses:** Osmani trabalha na empresa que faz o Claude Code e admite: "I'm not neutral" [12].

## Não verificado
- Data e conteúdo do primeiro commit do repositório; data da versão 0.5.0; tamanho do CLAUDE.md da raiz.
- Histórico linha a linha das skills (commits individuais não lidos).
- Palestras em vídeo, podcasts (Pragmatic Engineer, Beyond Coding) e o livro "Agentic Engineering": não consultados por falta de orçamento.
- Se Osmani usa um critério explícito para descartar uma sessão inteira.
- Qualquer fala de Osmani dirigida a quem não programa, depois de 2025.

## Fontes
1. Addy Osmani, página inicial e biografia, addyosmani.com, lida em 20/11/2026. https://addyosmani.com/
2. Addy Osmani, "My LLM coding workflow going into 2026", 4/1/2026. https://addyosmani.com/blog/ai-coding-workflow/
3. Addy Osmani, README de addyosmani/agent-skills, lido em 20/11/2026. https://github.com/addyosmani/agent-skills
4. addyosmani/agent-skills: releases e SKILL.md (spec-driven-development, test-driven-development), lidos em nov./2026. https://github.com/addyosmani/agent-skills/releases ; https://github.com/addyosmani/agent-skills/blob/main/skills/spec-driven-development/SKILL.md ; https://github.com/addyosmani/agent-skills/blob/main/skills/test-driven-development/SKILL.md
5. Addy Osmani, "Agentic Autonomy Levels", 3/7/2026. https://addyo.substack.com/p/agentic-autonomy-levels
6. Addy Osmani, "Agentic Verification", 14/10/2026. https://addyo.substack.com/p/agentic-verification
7. Addy Osmani, post no X, out./2026. https://x.com/addyosmani/status/2113677798774898773
8. Addy Osmani, "Agent Skills", 3/5/2026. https://addyosmani.com/blog/agent-skills/
9. Addy Osmani, "How the Claude Code team thinks about verification", 16/11/2026. https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/
10. Addy Osmani, using-agent-skills/SKILL.md, lido em 20/11/2026. https://github.com/addyosmani/agent-skills/blob/main/skills/using-agent-skills/SKILL.md
11. Addy Osmani, "Audit your Agent files", 27/8/2026. https://addyosmani.com/blog/audit-your-agent-files/
12. Addy Osmani, "The Code Nobody Reads", 28/9/2026. https://addyo.substack.com/p/the-code-nobody-reads
13. Addy Osmani, "Own the Outer Loop", 9/7/2026. https://addyo.substack.com/p/own-the-outer-loop
14. Boris Cherny, thread no X, 2/1/2026. https://x.com/bcherny/status/2007179832300581177 ; https://x.com/bcherny/status/2007179861115511237
15. Relato do vídeo "Reflecting on a year of Claude Code" (Cherny e Cat Wu, 8/6/2026), por terceiros. https://howborisusesclaudecode.com/
16. Y Combinator, "Boris Cherny: We Cut 80% of Claude Code's Prompt", jul./2026. https://www.ycombinator.com/library/UN-boris-cherny-we-cut-80-of-claude-code-s-prompt
17. Fortune, "The head of Claude Code hasn't 'written a line of code by hand' in 8 months", 11/6/2026. https://fortune.com/2026/06/11/anthropic-claude-boris-cherny-doesnt-write-code-by-hand-anymore/
18. Addy Osmani, "Vibe Coding for Beginners", sem data. https://vibe.addy.ie/
19. Addy Osmani, "Beyond Vibe Coding" (O'Reilly), página do livro. https://www.goodreads.com/book/show/232301660-beyond-vibe-coding

---

## Fontes consultadas (lista registrada pela ferramenta de pesquisa)

> Esta lista não faz parte do texto original do relatório. Foi anexada ao salvar o arquivo, a partir das fontes que a Pesquisa Profunda registrou durante a coleta.

1. https://addyosmani.com/
2. https://addyosmani.com/blog/ai-coding-workflow/
3. https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/
4. https://github.com/addyosmani/agent-skills/blob/main/skills/using-agent-skills/SKILL.md
5. https://skillsmp.com/creators/addyosmani/agent-skills/skills-interview-me
6. https://github.com/addyosmani/agent-skills/blob/main/skills/spec-driven-development/SKILL.md
7. https://github.com/addyosmani/agent-skills
8. https://addyo.substack.com/p/agentic-autonomy-levels
9. https://addyo.substack.com/p/agentic-verification
10. https://x.com/addyosmani/status/2113677798774898773
11. https://explainx.ai/blog/addy-osmani-agent-skills-production-pack-github-trending-2026
12. https://github.com/addyosmani/agent-skills/blob/aeac41d4/CLAUDE.md?plain=1
13. https://arceapps.com/blog/agent-skills-addyosmani-lifecycle-completo/
14. https://github.com/addyosmani/agent-skills/blob/main/skills/test-driven-development/SKILL.md
15. https://github.com/addyosmani/agent-skills/blob/main/skills/incremental-implementation/SKILL.md
16. https://github.com/addyosmani/agent-skills/blob/main/skills/code-review-and-quality/SKILL.md
17. https://github.com/addyosmani/agent-skills/blob/main/AGENTS.md
18. https://zread.ai/addyosmani/agent-skills
19. https://dev.to/_cbd692d476c5faf3b61bcf/addy-osmanis-agent-skills-5-hidden-uses-in-49k-stars-of-workflow-magic-37c8
20. https://landscape.jimmysong.io/projects/addyosmani-agent-skills/
21. https://addyosmani.com/blog/agent-skills/
22. https://newreleases.io/project/github/addyosmani/agent-skills/release/0.5.0
23. https://github.com/addyosmani/agent-skills/releases/tag/0.6.1
24. https://github.com/addyosmani/agent-skills/releases/tag/0.6.2
25. https://github.com/addyosmani/agent-skills/releases
26. https://skillselion.com/guides/addy-osmani-agent-skills-claude-code
27. https://medium.com/@addyosmani/my-llm-coding-workflow-going-into-2026-52fe1681325e
28. https://addyosmani.com/blog/audit-your-agent-files/
29. https://addyo.substack.com/p/the-code-nobody-reads
30. https://x.com/addyosmani/article/2074927530482835916
31. https://addyo.substack.com/p/own-the-outer-loop
32. https://addyo.substack.com/p/my-llm-coding-workflow-going-into
33. https://gist.github.com/eldermoraes/9bc426c67410081e1881b1b5127764b5
34. https://digitalstrategy-ai.com/boris-cherny-claude-code-workflow
35. https://howborisusesclaudecode.com/
36. https://x.com/bcherny/status/2007179832300581177
37. https://www.ycombinator.com/library/UN-boris-cherny-we-cut-80-of-claude-code-s-prompt
38. https://lucadidomenico.studio/en/blog/delete-claude-md-every-6-months
39. https://x.com/bcherny/status/2007179861115511237
40. https://fortune.com/2026/06/11/anthropic-claude-boris-cherny-doesnt-write-code-by-hand-anymore/
41. https://world.hey.com/merovex/coding-is-solved-now-what-e6e7a64b
42. https://vibe.addy.ie/
43. https://ytx-readings.github.io/AI/books/programming/Beyond%20Vibe%20Coding%20From%20Coder%20to%20AI-Era%20Developer%20(Addy%20Osmani)%20(Z-Library).pdf
44. https://skills.addy.ie/
