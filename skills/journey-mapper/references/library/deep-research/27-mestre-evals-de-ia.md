# Como Hamel Husain e Eugene Yan avaliam recursos de IA em produto: método, regras e tradução para quem dirige agentes de código

**Coleta feita em 2026-11-20.** Todos os números abaixo foram lidos nessa data, salvo indicação em contrário.

Os dois concordam que uma avaliação começa por olhar os dados reais, e não por escolher métricas ou ferramentas. Primeiro, um humano lê saídas reais do produto e anota os defeitos. Depois esses defeitos viram casos rotulados como passa/falha (pass/fail). Só então se constrói um juiz automático (LLM-as-judge), que precisa ser conferido contra os rótulos humanos antes de alguém confiar nele. Para você, isso significa uma coisa prática: o seu agente nunca pode declarar que um recurso de IA "funciona" sem mostrar exemplos reais lidos, a taxa de falha medida e a prova de que o juiz concorda com você.

## TL;DR

- **O método:** olhe os dados primeiro. Ler e anotar registros de execução (traces) vem antes de qualquer métrica: o FAQ de Husain e Shankar manda anotar "at least 30 traces yourself" antes de ver sugestões de um agente, dentro de um conjunto de "roughly 100 diverse traces". Avaliações são binárias (passa/falha), cada uma mede uma coisa só, e o juiz automático é tratado como um classificador. Ele é validado com divisão de dados em treino/desenvolvimento/teste (train/dev/test) e medido por precisão e recall, nunca só por "acurácia". [Corroborada: Husain [5][7][8][11]; Yan [15][16]]
- **Onde divergem:** Hamel diz "em geral não" ao desenvolvimento guiado por avaliação (eval-driven development). Eugene Yan, a Anthropic e a OpenAI recomendam esse desenvolvimento. Hamel também criticou publicamente, em outubro de 2026, a ferramenta de avaliação automática da Anthropic para o Claude Code, porque ela propõe avaliações antes de você olhar os dados. [Primária [1][6][16][21][22]]
- **Para você:** peça ao agente a lista de defeitos encontrados em saídas reais e um app de revisão para você mesmo rotular. Exija o número de concordância entre o juiz e você, medido num conjunto que o agente não viu. O agente faz sozinho o encanamento, a amostragem, o agrupamento das suas notas e os testes de código. Você nunca terceiriza a decisão do que é "bom". [Inferência baseada em [2][11][17]]

---

## Key Findings

1. **Hamel publicou skills (habilidades instaláveis para agentes de código) específicas para avaliação.** Eugene não publicou nenhuma.
   - O pacote atual tem 9 skills, mantidas com Shreya Shankar no repositório ai-evals-course/evals-skills. Em 2026-11-20 a página do repositório no GitHub mostrava 1,8 mil estrelas, 130 forks, 16 observadores (watchers) e 73 commits, sob licença Apache-2.0. [Primária [3]]
   - Eugene publicou trechos do seu `CLAUDE.md` pessoal e descreveu skills próprias (`/polish`, `/write`, `/daily`), mas não um pacote de avaliação. [Primária [17]]
2. **As regras centrais coincidem entre os dois.** Ambos defendem rótulos binários, um avaliador por dimensão, juiz calibrado contra humanos, e humanos sempre no circuito. [Corroborada [5][15][16]]
3. **A principal discordância com os laboratórios é sobre ordem.** O debate não é sobre se avaliar, e sim sobre quando escrever a avaliação: antes ou depois de observar falhas reais. [Primária [6][21][22]]
4. **De 2025 para cá, Hamel automatizou mais a análise de erros, sem abrir mão de um humano rotulando.**
   - A skill manual `error-analysis` foi substituída pela `error-discovery`, em que o agente monta o app de revisão e agrupa as notas. [Primária [3][4][26]]
   - Ele passou a recomendar que você anote ao menos 30 registros antes de ver sugestões do agente. [Primária [8]]
5. **Ninguém falou diretamente com quem não programa e dirige agentes.** Hamel fala com gerentes de produto (PMs) e especialistas de domínio. As recomendações para o seu caso são, em boa parte, [Inferência].

---

## 1. O fluxo de trabalho real, do pedido ao recurso de IA entregue com medição

### Hamel Husain (com Shreya Shankar)

A entrevista de Hamel ao TwoSetAI (2026-11-09) é a descrição mais completa e recente do fluxo, numa oficina ao vivo. Ela está na nota [11]. O fluxo tem nove passos.

1. **Decidir se precisa de avaliação.**
   - Para um assistente pessoal com um único usuário, que lê todas as saídas, ele diz que "probably wouldn't do evals". Nesse caso a pessoa já avalia implicitamente. [Primária [11]]
   - A avaliação começa a valer quando outras pessoas usam o produto. [Primária [11]]
2. **Juntar registros de execução (traces).** Cada registro é a sessão inteira: instrução de sistema (system prompt), chamadas de ferramenta e o que foi recuperado. [Primária [11]]
3. **Construir uma interface de anotação sob medida.**
   - Se o produto manda e-mails, a interface mostra um e-mail com Para/CC, "not JSON logs" (em vez de JSON cru). [Primária [11]]
   - Para ele, isso é tarefa ideal para o agente de código. [Primária [11]]
   - Ao revisar a ferramenta da Anthropic, ele chamou rotular dados em chat ou Markdown de "the most painful way you can think of to label data". [Primária [1]]
4. **Amostrar de propósito, com quatro fontes** [Primária [11]]:
   - um pouco de amostra aleatória;
   - buscas dirigidas por reclamações conhecidas;
   - agrupamentos (clusters);
   - casos fora da curva (outliers), como sessões com muitas chamadas de ferramenta.
5. **Codificação aberta (open coding).**
   - Ler cerca de 100 registros, de cima para baixo, e parar no primeiro problema grave, porque erros a montante causam os de jusante. [Primária [8][11]]
   - As notas são livres e escritas de modo que outra pessoa (ou um modelo) entenda. [Primária [11]]
   - "100" não é número mágico. É para "reduce your anxiety" e começar. O critério de parada é a saturação teórica (theoretical saturation): parar quando não aparecem categorias novas. [Primária [11]; FAQ via [7]]
6. **Categorizar e contar.** Para ele, "Counting is the most powerful data science technique". [Primária [11]]
7. **Decidir o destino de cada falha.**
   - Falhas óbvias (ferramenta quebrada, documento ausente) são apenas corrigidas, sem virar avaliação.
   - Só ganha avaliação o que exige muitos experimentos para resolver. [Primária [11]]
   - Antes de cada avaliação, ele faz uma análise de custo-benefício. [Primária [6]]
8. **Escolher o avaliador mais barato que resolva.**
   - A ordem é: teste de unidade, depois classificador, depois juiz LLM, o mais caro. [Primária [11]]
   - A skill `write-judge-prompt` diz "Exhaust code-based options before reaching for a judge". [Primária [23]]
9. **Validar o juiz como classificador.**
   - Os exemplos do prompt saem do treino; o prompt é iterado no conjunto de desenvolvimento (dev); a rodada final é feita uma única vez no teste. [Primária [5][11][23]]
   - A skill `validate-evaluator` pede taxa de verdadeiros positivos e de verdadeiros negativos (TPR e TNR) acima de 90% no dev. [Primária [23]]

**Medição contínua.**
- Com o juiz validado, ele é aplicado a registros novos de produção para estimar a taxa real de erro e sinalizar casos. Também entra no "harness" (o arcabouço de testes) para o agente melhorar o sistema. [Primária [11]]
- Ele avisa sobre esse último uso: "You have to be careful that your coding agent doesn't cheat". [Primária [11]]
- A análise de erros deve ser refeita a cada mudança significativa: recurso novo, troca de prompt ou de modelo. [Primária [7]]

**Quando descartar e recomeçar.**
- Avaliações que sempre dão 100% são "worthless" (inúteis) e devem ser aposentadas ou rodadas com menos frequência. [Primária [11]]
- Um prompt de juiz que enumera casos específicos de um único registro é sinal de sobreajuste (overfitting) e deve ser refeito. [Primária [11]]
- Uma ferramenta que não põe a leitura de dados no centro "it's not worth using". [Primária [1]]

### Eugene Yan

Eugene descreve três passos em "Product Evals in Three Simple Steps" (2025-11-23). [Primária [15]]

1. **Rotular dados.**
   - Começa com uma planilha que tem colunas de entrada, saída, metadados e rótulo.
   - O alvo é de 50 a 100 falhas em pelo menos 200 amostras. Um conjunto equilibrado importa mais que um grande.
   - Para obter falhas "orgânicas", ele usa modelos menores. Defeitos sintéticos gerados por um modelo forte tendem a ficar fora da distribuição real.
2. **Alinhar o avaliador.**
   - Divide os dados em 75% para desenvolvimento e 25% para teste.
   - Usa um avaliador por dimensão.
   - Em comparações par a par, roda duas vezes trocando a ordem dos candidatos, para controlar o viés de posição.
   - Mede precisão, recall e o kappa de Cohen.
3. **Rodar o harness a cada mudança de configuração.**
   - O harness é integrado ao pipeline de experimentos e devolve uma linha de planilha que o PM cola no Excel.
   - Ele calcula o tamanho de amostra pelo intervalo de confiança. Com 200 amostras e 3% de defeitos, o intervalo de confiança de 95% é 3% ± 2,4% (de 0,6% a 5,4%), insuficiente para afirmar "abaixo de 5%". Com 400 amostras, cai para 3% ± 1,7%, e o teto de 4,7% fica abaixo da exigência de 5%.

No texto anterior (2025-04-20), Eugene enquadra avaliação como "the scientific method in disguise". O ciclo é: observar, anotar, formular hipótese, experimentar, medir e analisar erros. Ele também defende o desenvolvimento guiado por avaliação. [Primária [16]]

**Como Eugene trabalha com agentes.** Isto é sobre o trabalho com agentes em geral, não só sobre avaliação. [Primária [17]]
- Contexto organizado (`~/src`, `~/vault`, `INDEX.md` anotado por projeto).
- Delegação com "intent, constraints, and success criteria upfront" (intenção, restrições e critérios de sucesso definidos de antemão).
- Um exemplo de delegação de avaliação inteira: montar contêineres, rodar cada avaliação *n* vezes para ter intervalos de confiança e usar subagentes para ler as transcrições e confirmar que as avaliações rodaram corretamente.
- Uma "escada de verificação", do mais barato ao mais caro: hooks pós-edição que rodam `ruff format` e `ruff check --fix` nos arquivos alterados (determinísticos e sem custo de tokens), depois testes, avaliações e revisão por LLM.
- Uma segunda sessão que vigia a primeira contra a especificação, para detectar desvio de execução e de direção.
- Regra-chave: "You can't delegate what you can't verify". [Primária [17]]

---

## 2. Arquivos de instrução e skills publicados

### Hamel: o pacote `evals` (ai-evals-course/evals-skills)

**Versão de março de 2026** (repositório hamelsmu/evals-skills, hoje arquivado).
- Sete skills: eval-audit (porta de entrada), error-analysis, generate-synthetic-data, write-judge-prompt, validate-evaluator, evaluate-rag e build-review-interface. [Primária [4]; dados do subagente via [23]]
- A skill `error-analysis` era um roteiro manual. Um de seus passos era "Collect ~100 representative traces". [Fonte única: espelho skills.sh [23]]

**Versão atual.**
- Nove skills. Entraram `evals-start` (roteador), `error-discovery` (no lugar de error-analysis) e `write-code-eval`. [Primária [2][3]]
- O repositório antigo foi arquivado em 2026-08-16. [Fonte única: página do GitHub relatada pelo subagente [4]]
- `write-code-eval` veio pelo PR #17, aberto em 2026-09-24. [Fonte única [24]]

**O que cada skill contém.** Trechos lidos via skills.sh e README em 2026-11-20 [Primária [3][23]]:
- `error-discovery`. Lê o conjunto de dados, desenha a codificação visual e constrói "a single-file HTML review app served by a Python stdlib server" (um app de revisão em um único arquivo HTML, sem dependências). Agrupa os dados, escolhe uma amostra diversa e roda um ciclo interativo: você escreve notas, o agente as organiza em modos de falha e propõe novas amostras. O README a chama de "the most important" e diz "You should only write evals after doing this step".
- `write-judge-prompt`. "Each judge checks exactly one thing." O prompt tem quatro componentes obrigatórios e a crítica vem antes do veredito. Exige ao menos 20 exemplos que passam e 20 que falham, rotulados por humanos.
- `validate-evaluator`. Divide os dados em treino 10–20%, dev 40–45% e teste 40–45%. Itera até TPR e TNR acima de 90% no dev, roda o teste uma vez e aplica correção de viés. Exige rótulos de especialista de domínio, não terceirizados.
- `eval-audit`. Gera uma lista priorizada de problemas em seis áreas. O anti-padrão é auditar "as a checklist without inspecting actual artifacts" (como lista de verificação, sem inspecionar os artefatos reais).
- `write-code-eval`. Três passos. "If the rule requires interpretation, use write-judge-prompt."

**Tamanho.** Não consegui contar linhas nem palavras. Um espelho estima a antiga `error-analysis` em cerca de 5 mil tokens. [Fonte única; ver "Não verificado"]

**Prompt de uso recomendado hoje.** Rodar `evals-start` e seguir a skill que ele escolher. Se for `eval-audit`, investigar cada área com um subagente separado, em paralelo. [Primária [2]]

**Outras skills de Hamel, fora de avaliação.**
- `reverse-eng-site-skill`, de julho de 2026, transforma tráfego de navegador num cliente de API testado. [Fonte única [27]]
- Não encontrei um `CLAUDE.md` ou `AGENTS.md` público dele. [Ver "Não verificado"]

### Eugene: `CLAUDE.md` pessoal (trechos)

Eugene chama seu `~/.claude/CLAUDE.md` de "a behavioral contract" (um contrato de comportamento). A versão aparada que ele publicou tem quatro regras de comportamento [Primária [17]]:
- "Be direct and push back when you disagree" (seja direto e discorde quando discordar).
- Dizer que está incerto em vez de chutar com confiança.
- "investigate the root cause before retrying" (investigar a causa raiz antes de tentar de novo).
- "Keep diffs scoped to the task: no drive-by reformats or unrelated refactors" (mudanças restritas à tarefa, sem reformatações nem refatorações alheias).

A organização dos arquivos segue estas práticas [Primária [17]]:
- Três níveis: global, repositório, projeto.
- Quando o `CLAUDE.md` cresce, partes viram guias carregados sob demanda (`~/.claude/guides/evals.md`), porque um arquivo longo "can become a context tax" (vira um imposto de contexto).
- Skills ficam pequenas e focadas em fluxo.
- Regra para criar skills: "If you do something ≥ once a week, make it a skill."
- Skills são refinadas pela transcrição da sessão, não editando o arquivo à mão.
- Cada regra vive em um lugar só.
- Ele examinou ~2.500 falas suas em sessões passadas e uma parcela considerável continha correções como "can you also…", "did you check…" e "still wrong". Essas correções viraram regras ou passos de verificação.

---

## 3. Regras que repetem e a razão de cada uma

| Regra | Quem | Razão dada |
|---|---|---|
| Olhe os dados antes de escrever avaliações | Ambos [1][5][11][16] | "AI can't read your mind" (a IA não lê sua mente). Os critérios só surgem ao ver as saídas, o fenômeno de "criteria drift" (deriva de critérios). [5][11] |
| Rótulos binários, não escala 1–5 | Ambos [5][11][15] | A diferença entre 3 e 4 é sutil e difícil de calibrar. Stakeholders pedem escalas e "exactly *zero*" ajustam o limiar depois. [15] Decisões de produto são sim/não. [11] |
| Um avaliador por dimensão ou falha | Ambos [1][15][23] | O "God Evaluator" (avaliador que mede tudo) "I've never seen this work well". [15] Hamel criticou um avaliador da Anthropic que juntava quatro checagens. [1] |
| Valide o juiz como classificador | Ambos [5][15][16] | "Verifying classifiers has become a lost art". [5] Acurácia esconde falhas raras; use precisão e recall. [5] |
| Métricas genéricas não servem | Hamel [5][11]; OpenAI concorda [22] | "If you see helpfulness score of 3.2, what are you going to do with that?" [11] |
| Especialistas de domínio rotulam; não terceirize | Ambos [5][16][23] | Rotular é o que define o que se quer. [5] |
| Leia sempre o prompt do juiz | Hamel [1][11] | "Always read the prompt." A metade das vezes você ficará insatisfeito. [11] |
| Humano continua no circuito, mesmo com juiz automático | Ambos [5][16] | Evaluators automáticos "can't compensate for neglect" (não compensam o descaso). [16] |
| A meta é desempenho humano, não perfeição | Eugene [15] | O kappa entre humanos chega a 0,2–0,3. Anotadores cansados perdem até 50% dos defeitos. [15] |
| Se é difícil de avaliar, redesenhe o produto | Hamel [13] | "This objection is a product smell": o que é difícil de verificar para você também é para o usuário. [13] |

---

## 4. Erros típicos e como evitam: a versão "avaliação" dos erros de agente

| Erro clássico de agente | Equivalente em avaliação | Como evitam |
|---|---|---|
| Código a mais | Avaliações demais, ou um avaliador que junta várias falhas | Avaliar só o que exige experimentos, com custo-benefício [6][11]; um avaliador por falha [15][23] |
| Mudança fora do pedido | O agente "melhora" o sistema colando casos de falha no prompt ou inventando critérios | Eugene: "Keep diffs scoped to the task" [17]. Hamel: um prompt de juiz que lista casos específicos é trapaça ou sobreajuste [11]. A própria Anthropic: "Never paste failures into the prompt" [20] |
| "Pronto" sem prova | Declarar o recurso bom porque o painel mostra notas, ou porque o juiz "aprovou" | Juiz validado com teste separado [23]; relatar a taxa de aprovação em todas as avaliações (pass-all rate) junto com uma narrativa e métricas de produto [11]; Eugene usa intervalos de confiança [15] |
| Teste que não testa | Avaliação saturada (sempre 100%), juiz sem validação, dados sintéticos homogêneos, exemplos do prompt reaproveitados no teste | Aposentar avaliações saturadas [11]; "Any example used in the judge prompt must be excluded" dos conjuntos dev e teste [23]; sintético só por dimensões escolhidas [5][11] |

Outros erros que Hamel lista em "The Revenge of the Data Scientist" [Primária [5]]:
- pedir ao juiz algo vago como "is it helpful?";
- fazer anotadores lerem JSON cru;
- relatar notas não calibradas sem intervalo de confiança;
- "Automating Too Much" (automatizar demais): LLMs "cannot look at the data for you" (não podem olhar os dados por você).

---

## 5. O que mudou de 2025 até hoje e o que foi abandonado

**Hamel** [Primária, salvo indicação]
- **Out/2025 a mar/2026: de texto a skill.** O FAQ e os textos viraram skills instaláveis (2026-03-02), com `eval-audit` como porta de entrada. [2][4]
- **Jun/2026: produto antes da avaliação.** "It's Hard to Eval" desloca o foco para desenhar o produto de modo que o usuário consiga verificar a saída. [13]
- **Jul/2026: reavaliação das ferramentas automáticas.** "Do Automated Evals Work?" comparou ferramentas automáticas com rótulos humanos em 100 registros.
  - Conclusão relatada: elas "performed admirably" mas não pegam interações que "looked correct" e ainda assim deixam a experiência ruim. [Fonte única: trecho do texto de Saha & Husain [12]; não li o texto inteiro]
  - Isso suaviza a posição anterior, de não terceirizar a avaliação a um LLM. [12]
- **Jul–ago/2026: `error-discovery`.** Ela substitui o roteiro manual. O agente constrói o app, faz aprendizado ativo e agrupa as notas. [3][14][26]
- **Ago/2026: abandono do repositório pessoal.** hamelsmu/evals-skills foi arquivado e a manutenção passou a ser conjunta com Shreya. [3][4]
- **Set/2026: FAQ reescrito ("AI Evals: Everything You Need to Know", 2026-09-18).** Inclui a orientação de anotar ao menos 30 registros antes de ver sugestões de um agente. [7][8]
- **Set/2026: `write-code-eval`.** Reforça "código primeiro, juiz depois". [24]
- **Out/2026: crítica pública à ferramenta da Anthropic.** [1]
- **O que foi abandonado:** a análise de erros puramente manual, em planilha, como caminho principal. Ela continua citada como introdução [Inferência a partir de [3][14]]. Também foi abandonada a skill `error-analysis` como nome e fluxo. [3]

**Eugene**
- **2024: AlignEval.** Um app para rotular e otimizar o juiz. Este texto é anterior a 2025. [19]
- **2025: dois textos de processo.** A prática foi codificada em "eval-process" (abril) e "Product Evals" (novembro). [15][16]
- **Mudança de emprego.** Ele saiu da Amazon e hoje se apresenta como "Member of Technical Staff at Anthropic". [15][17]
- **2026: novos focos.** Avaliações de cibersegurança, com alvo isolado (sandbox), insumos que controlam a dificuldade, ferramentas e um corretor (grader) "typically deterministic" (normalmente determinístico) [18]. Também a organização do próprio trabalho com agentes. [17]
- **Não achei abandono explícito declarado por Eugene.** [Ver "Não verificado"]

---

## 6. Onde discordam da documentação da Anthropic e da OpenAI, e do que depende cada lado

**(a) Escrever a avaliação antes ou depois de ver falhas.**
- Hamel e Shreya respondem "Generally no" ao desenvolvimento guiado por avaliação, porque LLMs têm "infinite surface area for potential failures". A exceção são restrições conhecidas, como "never mention competitors". [Primária [6]]
- A Anthropic diz "We recommend practicing eval-driven development". [Primária [21]] A OpenAI diz "Adopt eval-driven development: Evaluate early and often". [Primária [22]]
- Eugene fica do lado dos laboratórios: "First, write some evals; then, build systems that pass those evals." [Primária [16]]
- **Do que depende.** Se os modos de falha são previsíveis (regras, formatos, tarefas de código com testes), escrever antes funciona. Se o produto é aberto e conversacional, só os dados revelam o que importa. [Inferência]
- Observação: a Anthropic também diz que avaliações no início servem para "explicitly encode expected behavior" (codificar explicitamente o comportamento esperado) quando duas pessoas leem a especificação de jeitos diferentes. É um argumento de alinhamento de equipe, não de descoberta de falhas. [Primária [21]]

**(b) Ferramenta de avaliação automática no Claude Code.**
- Hamel testou `/claude-api build-eval` e `hill-climb` e fez três críticas [Primária [1]]:
  - a ferramenta "pushes you to create an eval before looking at data" (empurra você a criar a avaliação antes de olhar os dados);
  - pede validação "without enough context" (sem contexto suficiente);
  - criou um avaliador com escopo amplo demais.
- Ele elogiou a descoberta de problemas, chamada de "the strongest performance I've seen" em abordagem de uma só passada. Concordou com o texto da Anthropic em princípios como olhar os dados e não saturar avaliações. [Primária [1]]
- O texto da Anthropic (2026-09-28) prevê uma página de revisão das entradas e pausas para aprovação. [Primária [20]]
- **Do que depende.** A divergência é de ordem e de interface (chat contra app), não de princípio. Hamel relata que o autor do plugin prometeu ajustes. [Primária [1]] Não verifiquei se mudou depois.

**(c) Avaliações em 100%.**
- A Anthropic separa dois tipos: avaliações de capacidade, que começam baixas, e de regressão, que "should have a nearly 100% pass rate" (devem ficar perto de 100%). [Primária [21]]
- Hamel diz que avaliações sempre em 100% são inúteis, mas aceita testes de unidade em 100%. [Primária [11]]
- **Do que depende.** As duas posições são compatíveis se você chamar as checagens de regressão de "testes" e reservar "avaliação" para o que ainda falha. [Inferência]

**(d) Escalas e rubricas.**
- O texto da Anthropic de janeiro lista "rubric-based scoring" e pontuação ponderada. [Primária [21]]
- O `build-eval` de setembro já usa "checkable claims (not a 1-to-5 scale)" (afirmações verificáveis, não escala de 1 a 5), o que converge com Hamel e Eugene. [Primária [20]]
- A OpenAI define metas numéricas contínuas, como "context recall of at least 0.85". [Primária [22]]
- **Do que depende.** Métricas contínuas de recuperação (busca em documentos) são calculáveis por código. A objeção de Hamel e Eugene é a escalas subjetivas dadas por juiz LLM. [Inferência]

**(e) Dados sintéticos.**
- A OpenAI lista dados sintéticos entre as fontes possíveis. [Primária [22]]
- A Anthropic os põe em último lugar, depois de produção, tickets e casos escritos à mão. [Primária [20]]
- Hamel os trata como "backup" e "smoke test" (teste de fumaça), gerados por dimensões. [Primária [11]]
- Eugene prefere falhas orgânicas de modelos menores. [Primária [15]]
- Aqui há convergência quase total. A OpenAI é a mais permissiva.

**Possível conflito de interesse a registrar.**
- Eugene trabalha na Anthropic. [Primária [17]]
- A bio de Hamel no X e a página do curso dizem "Evals @ OpenAI". O texto de um evento de novembro de 2026 o descreve como "independent consultant". [Fonte única cada [25]]
- Nenhum dos dois declarou que suas posições sobre a documentação dos laboratórios sejam afetadas por isso. [Inferência: vale ler as críticas com isso em mente]

---

## 7. O que recomendam a quem não programa

O que eles disseram:
- **O curso é para engenheiros e PMs**: a faixa do hamel.dev lida em 2026-11-20 diz "Join 5,000+ engineers & PMs" e anuncia a próxima turma para 30 de janeiro. O FAQ trata da colaboração entre PM e engenharia na análise de erros. [Primária [7]]
- **Domínio pesa mais que código.** Hamel insiste que quem rotula deve ser especialista de domínio, e não necessariamente quem programa. [Primária [5][23]]
- **Quem não é especialista também ajuda.** No X, ele respondeu que quem não é especialista de domínio "can help more than you think!" (pode ajudar mais do que imagina), sobretudo no começo. [Fonte única [28]]
- **Hamel recomenda material de PM.** Lista "From Noob to Automated Evals In A Week (as a PM)", de Teresa Torres, entre seus recursos. [Primária: lista de Hamel]
- **Eugene usa ferramentas de não programador.** Recomenda começar numa planilha e entregar os resultados num formato que PMs colam no Excel. [Primária [15]]

O que eles não disseram:
- Nenhum dos dois escreveu especificamente para alguém que não programa e dirige agentes de código. Tudo abaixo que trata desse caso é [Inferência].

**Inferências razoáveis**
- O seu papel é exatamente o que eles dizem que não pode ser automatizado: ler saídas reais, escrever o que está errado e decidir o que é "bom". Encanamento, app, amostragem e código podem ficar com o agente. [Inferência a partir de [5][11]]
- A crítica de Hamel ao "rotular em chat" vale ainda mais para você. Exija um app visual que mostre a saída como o usuário a vê. [Inferência a partir de [1][11]]

---

## 8. Tradução para o seu caso

### O que você passa a pedir diferente a partir de amanhã

1. **Peça uma janela para olhar, não uma avaliação.**
   - Pedido: "Antes de qualquer métrica, rode o recurso em casos reais (ou nos mais próximos do real), registre os traces e monte um app de revisão onde eu veja cada saída como o usuário veria. Amostre de forma diversa."
   - Base: [2][3][11]. [Inferência na forma do pedido]
2. **Rotule você mesmo, com notas livres.**
   - Ao menos 30 registros antes de olhar sugestões do agente [8]; meta de cerca de 100 [11].
   - Pare no primeiro problema grave de cada caso. [11]
3. **Peça a contagem.**
   - Pedido: "Agrupe minhas notas em modos de falha e me dê a contagem de cada um."
   - Você decide o que corrigir direto e o que merece avaliação. [11]
4. **Para cada avaliação, exija três provas:**
   - qual falha real ela mede (com exemplos);
   - se é código ou juiz, e por quê;
   - se for juiz, TPR e TNR no conjunto de teste que o agente não usou para ajustar o prompt. [23]
5. **Peça para ler o prompt do juiz em linguagem simples.** Se ele listar casos específicos, é sobreajuste. [1][11]
6. **Peça um relatório com intervalo de confiança.** Use a regra de bolso de Eugene: com 200 casos, ±2,4 pontos na taxa de defeitos. [15]

### O que o agente deve fazer sozinho (candidatas a regra de skill)

- Instrumentar o recurso para gravar traces completos. [11]
- Construir e iterar o app de revisão, amostrar e agrupar as suas notas. [3]
- Preferir checagens por código (formato, campos, chamada de ferramenta certa) antes de juiz. [23]
- Separar treino/dev/teste e nunca reutilizar exemplos do prompt no teste. [23]
- Ao melhorar o sistema contra a avaliação, mudar uma coisa por vez, reverter se só o treino melhorar e nunca colar falhas no prompt. [20]
- Manter as mudanças restritas ao pedido. [17]
- Reportar honestamente quando o ganho está dentro do ruído. [20]

---

## Regras

As fichas abaixo são para virar regras de skill. Cada uma tem seis campos.

**Regra 1**
- **Regra:** Leia e mostre saídas reais ao humano antes de propor qualquer avaliação.
- **Fonte:** Hamel [1][5][11]; Eugene [16]. [Corroborada]
- **Quando vale:** recurso novo, mudança de prompt ou modelo, ou queixa de usuário.
- **Quando não vale:** uma restrição conhecida e objetiva ("nunca citar concorrentes") [6], ou uma ferramenta pessoal com um único usuário. [11]
- **Como conferir:** existe um app de revisão com casos reais e notas suas antes do primeiro arquivo de avaliação.
- **O que você vê quando é ignorada:** o agente entrega um painel com "notas de qualidade" sem que você tenha visto um único caso.

**Regra 2**
- **Regra:** Faça a interface de revisão mostrar a saída como o usuário a vê.
- **Fonte:** Hamel [1][11]. [Primária]
- **Quando vale:** sempre que um humano rotula.
- **Quando não vale:** saídas puramente estruturadas, como um rótulo de classe.
- **Como conferir:** abrir o app e ver e-mail como e-mail e resposta como resposta, sem JSON.
- **O que você vê quando é ignorada:** pedem para você "conferir um arquivo .md" ou ler JSON no chat.

**Regra 3**
- **Regra:** Use rótulo binário (passa/falha) por critério; para comparações subjetivas, use vence/perde/empata.
- **Fonte:** Eugene [15]; Hamel [5][11]. [Corroborada]
- **Quando vale:** juízes LLM e rótulos humanos.
- **Quando não vale:** métricas calculáveis por código, como recall de documentos recuperados. [22] [Inferência]
- **Como conferir:** o esquema de rótulos só aceita 0/1 (ou vence/perde/empata).
- **O que você vê quando é ignorada:** notas "3,7 de 5" que ninguém sabe transformar em decisão.

**Regra 4**
- **Regra:** Crie um avaliador por modo de falha e combine-os por regra simples.
- **Fonte:** Eugene [15]; Hamel [1][23]. [Corroborada]
- **Quando vale:** sempre.
- **Quando não vale:** —
- **Como conferir:** cada avaliador tem um nome de falha concreto, como "não escala para humano".
- **O que você vê quando é ignorada:** um "score de qualidade" que cai e ninguém sabe por quê.

**Regra 5**
- **Regra:** Tente checagem por código antes de usar juiz LLM.
- **Fonte:** skills write-judge-prompt e write-code-eval [23]; Anthropic concorda [20]. [Corroborada]
- **Quando vale:** formato, campos, ferramenta chamada, limites numéricos.
- **Quando não vale:** tom, adequação, nuance de experiência.
- **Como conferir:** o relatório indica, para cada avaliação, "código" ou "juiz" e a justificativa.
- **O que você vê quando é ignorada:** custo e lentidão altos, e um juiz decidindo se um JSON é válido.

**Regra 6**
- **Regra:** Valide o juiz contra rótulos humanos com divisão treino/dev/teste e relate TPR e TNR no teste.
- **Fonte:** validate-evaluator [23]; Hamel [5]; Eugene (precisão, recall, kappa) [15]. [Corroborada]
- **Quando vale:** todo juiz LLM.
- **Quando não vale:** checagens por código (validadas por casos conhecidos). [23]
- **Como conferir:** uma tabela com N, TPR e TNR no teste, rodada uma única vez.
- **O que você vê quando é ignorada:** "o juiz aprovou 95%" e, ao abrir os casos, você discorda de vários.

**Regra 7**
- **Regra:** Nunca use exemplos do prompt do juiz nos conjuntos dev ou teste, e nunca cole falhas no prompt do sistema.
- **Fonte:** write-judge-prompt [23]; Anthropic [20]. [Corroborada]
- **Quando vale:** sempre.
- **Quando não vale:** —
- **Como conferir:** o agente lista os IDs usados no prompt e prova que não estão no teste.
- **O que você vê quando é ignorada:** os números de teste são ótimos e o recurso falha com usuários novos.

**Regra 8**
- **Regra:** Ao melhorar o sistema contra a avaliação, mude uma coisa por vez e reverta se só o treino melhorar.
- **Fonte:** Anthropic hillclimb [20]; Hamel ("cheat") [11]. [Corroborada]
- **Quando vale:** otimização iterativa por agente.
- **Quando não vale:** correções óbvias de bug, que são só corrigidas. [11]
- **Como conferir:** um histórico de rodadas com treino e teste lado a lado, e reversões registradas.
- **O que você vê quando é ignorada:** o prompt cresce com regras estranhas e específicas a cada rodada.

**Regra 9**
- **Regra:** Aposente ou rebaixe avaliações que sempre passam e acrescente avaliações para falhas novas.
- **Fonte:** Hamel [11]; Anthropic (graduação para regressão) [21]. [Corroborada, com nuance]
- **Quando vale:** revisões periódicas e após mudanças grandes.
- **Quando não vale:** testes de regressão críticos, que podem ficar em cerca de 100%. [21]
- **Como conferir:** o relatório separa "capacidade" de "regressão" e mostra a data da última análise de erros.
- **O que você vê quando é ignorada:** tudo verde há meses enquanto usuários reclamam.

**Regra 10**
- **Regra:** Relate taxas com intervalo de confiança e o tamanho da amostra.
- **Fonte:** Eugene [15]; Hamel ("without confidence intervals" é armadilha) [5]; Anthropic [20]. [Corroborada]
- **Quando vale:** qualquer decisão de lançar ou trocar modelo.
- **Quando não vale:** exploração inicial.
- **Como conferir:** cada número vem com "N =" e "±".
- **O que você vê quando é ignorada:** "melhorou de 88% para 90%" com 30 casos.

**Regra 11**
- **Regra:** Mantenha as mudanças restritas ao pedido e investigue a causa raiz antes de tentar de novo.
- **Fonte:** CLAUDE.md de Eugene [17]. [Primária]
- **Quando vale:** todo trabalho do agente.
- **Quando não vale:** —
- **Como conferir:** o diff só toca arquivos ligados à tarefa, e a mensagem explica a causa.
- **O que você vê quando é ignorada:** telas e comportamentos que você não pediu mudam junto.

**Regra 12**
- **Regra:** Se o recurso é difícil de avaliar, proponha mudanças de produto que exponham evidências ao usuário.
- **Fonte:** Hamel [13]. [Primária]
- **Quando vale:** saídas longas e opacas (relatórios, planos).
- **Quando não vale:** saídas já verificáveis.
- **Como conferir:** a interface mostra fontes e passos checáveis.
- **O que você vê quando é ignorada:** você não consegue dizer se a resposta está certa sem refazer o trabalho.

---

## Contradições e questões em aberto

1. **Desenvolvimento guiado por avaliação.** Hamel e Shreya são contra, como regra geral [6]. Eugene, a Anthropic e a OpenAI são a favor [16][21][22]. Não há resolução publicada entre eles.
2. **Quantos registros você mesmo deve ler.**
   - O FAQ diz para anotar ao menos 30 antes de ver sugestões do agente e começar com 100 para descoberta [8][9].
   - A entrevista mantém "100 traces" [11].
   - Uma fonte secundária diz que a skill pede 10 antes de sugerir erros [Fonte única, relatado pelo subagente; ver "Não verificado"].
   - Trate 30 como mínimo e 100 como meta.
3. **Tamanho do conjunto para validar o juiz.**
   - Eugene: 50–100 falhas em 200+ amostras, com divisão 75/25 [15].
   - Hamel: 100–200 exemplos rotulados por modo de falha [9], com divisão 10–20 / 40–45 / 40–45 [23].
   - Também diverge a régua: para Eugene, kappa de 0,4–0,6 já indica concordância substancial e "anything above 0.7 is excellent" (não um mínimo obrigatório), enquanto a skill exige TPR e TNR acima de 90%.
4. **Ferramentas automáticas.** Em julho de 2026 Hamel achou que "performed admirably" [12]. Em outubro de 2026 disse "I'd hold off" (eu esperaria) para a da Anthropic [1]. A diferença parece estar no fluxo (dados primeiro), não na qualidade da descoberta.
5. **Vínculo de Hamel.** A bio e o curso dizem "Evals @ OpenAI" [25], mas o evento de novembro de 2026 diz "independent consultant" [25]. Não resolvido.
6. **Escalas na Anthropic.** O texto de janeiro de 2026 aceita rubricas pontuadas [21]; o de setembro de 2026 as evita [20]. Não está claro se houve mudança oficial de posição.

## Não verificado

- O texto completo de "Do Automated Evals Work?". Só li trechos; o URL redirecionou [12].
- Contagem de linhas ou palavras das SKILL.md e o diff exato entre versões. Só vi os inícios, via skills.sh e README. A data de arquivamento (2026-08-16) e o PR #17 vieram do subagente.
- O `SETUP.txt` de Eugene (https://eugeneyan.com/assets/SETUP.txt) não foi lido.
- Se o plugin da Anthropic mudou depois da crítica de Hamel.
- Um `CLAUDE.md` ou `AGENTS.md` público de Hamel. Não encontrei.
- Abandonos explícitos declarados por Eugene. Não encontrei.
- A versão integral da página da OpenAI, que não tem data visível. Usei o trecho indexado [22].
- Ficaram de fora por orçamento de busca: o livro O'Reilly "Evals for AI Engineers" (não lido), os vídeos do curso e o podcast de Lenny com Hamel.

---

## Fontes

1. Hamel Husain, "Claude's new auto eval tool", Substack, 2026-10-01. https://hamelhusain.substack.com/p/claudes-new-auto-eval-tool
2. Hamel Husain e Shreya Shankar, "Evals Skills for Coding Agents", hamel.dev, 2026-03-02 (modificado em 2026-08-31). https://hamel.dev/blog/posts/evals-skills/
3. ai-evals-course, "evals-skills" (README e repositório), GitHub, lido em 2026-11-20. https://github.com/ai-evals-course/evals-skills
4. Hamel Husain, "hamelsmu/evals-skills" (descontinuado), GitHub, lido em 2026-11-20. https://github.com/hamelsmu/evals-skills
5. Hamel Husain, "The Revenge of the Data Scientist", hamel.dev, 2026-03-26. https://hamel.dev/blog/posts/revenge/
6. Hamel Husain e Shreya Shankar, "Q: Should I practice eval-driven development?", hamel.dev, 2025-07-27. https://hamel.dev/blog/posts/evals-faq/should-i-practice-eval-driven-development.html
7. Hamel Husain e Shreya Shankar, "AI Evals: Everything You Need to Know", hamel.dev, 2026-09-18. https://hamel.dev/blog/posts/evals-faq/
8. Hamel Husain e Shreya Shankar, "Q: Why is 'error analysis' so important in AI evals…", hamel.dev. https://hamel.dev/blog/posts/evals-faq/why-is-error-analysis-so-important-in-llm-evals-and-how-is-it-performed.html
9. Hamel Husain e Shreya Shankar, "Q: How many examples do I need for an eval?", hamel.dev. https://hamel.dev/blog/posts/evals-faq/how-many-examples-do-i-need-for-an-eval.html
10. Hamel Husain e Shreya Shankar, "Q: How do I evaluate agentic workflows?", hamel.dev. https://hamel.dev/blog/posts/evals-faq/how-do-i-evaluate-agentic-workflows.html
11. Angelina Yang (entrevista com Hamel Husain), "Look at Your Data Before You Write a Single Eval", TwoSetAI/Substack, 2026-11-09. https://angelinayang.substack.com/p/when-building-evals-is-a-waste-of
12. Antaripa Saha e Hamel Husain, "Do Automated Evals Work?", Parlance Labs, 2026-07-11. https://parlance-labs.com/blog/posts/auto-evals/
13. Hamel Husain, "'It's Hard to Eval' Is a Product Smell", hamel.dev, 2026-06-29. https://hamel.dev/blog/posts/eval-smell/
14. Hamel Husain, "Automating Error Analysis", hamel.dev (notas). https://hamel.dev/notes/llm/ai-product-engineering/evals-error-analysis.html
15. Eugene Yan, "Product Evals in Three Simple Steps", eugeneyan.com, 2025-11-23. https://eugeneyan.com/writing/product-evals/
16. Eugene Yan, "An LLM-as-Judge Won't Save The Product—Fixing Your Process Will", eugeneyan.com, 2025-04-20. https://eugeneyan.com/writing/eval-process/
17. Eugene Yan, "How to Work and Compound with AI", eugeneyan.com, 2026-05-03. https://eugeneyan.com/writing/working-with-ai/
18. Eugene Yan, "Patterns for Building Cybersecurity Evals", eugeneyan.com, 2026-06-21. https://eugeneyan.com/writing/cybersecurity-evals/
19. Eugene Yan, "AlignEval: Building an App to Make Evals Easy, Fun, and Automated", eugeneyan.com, 2024-11-03 (anterior a 2025). https://eugeneyan.com/writing/aligneval/
20. Lance Martin (Anthropic), "Automating eval design and hillclimbing with Claude", claude.dev, 2026-09-28. https://claude.dev/blog/automating-eval-design-and-hillclimbing/
21. Anthropic, "Demystifying evals for AI agents", 2026-01-09 (modificado em 2026-10-18). https://www.anthropic.com/research/demystifying-evals-for-ai-agents
22. OpenAI, "Evaluation best practices", sem data visível, lido em 2026-11-20. https://developers.openai.com/api/docs/guides/evaluation-best-practices
23. skills.sh, páginas das skills write-judge-prompt, validate-evaluator, error-discovery, eval-audit e write-code-eval (ai-evals-course/evals-skills), lidas em 2026-11-20. https://www.skills.sh/ai-evals-course/evals-skills/write-judge-prompt ; https://www.skills.sh/ai-evals-course/evals-skills/validate-evaluator ; https://www.skills.sh/ai-evals-course/evals-skills/error-discovery ; https://www.skills.sh/ai-evals-course/evals-skills/eval-audit ; https://www.skills.sh/ai-evals-course/evals-skills/write-code-eval
24. ai-evals-course, Pull Request #17 (write-code-eval), GitHub, 2026-09-24. https://github.com/ai-evals-course/evals-skills/pull/17
25. Hamel Husain, perfil no X (https://x.com/HamelHusain); Maven, "AI Evals For Engineers & PMs" (https://maven.com/parlance-labs/evals); Meetup, "How to Build Better Products with AI Evals", 2026-11-12 (https://www.meetup.com/lean-product/events/316860539/)
26. Hamel Husain, post no X sobre a skill error-discovery, 2026-08-17. https://x.com/HamelHusain/status/2089438973714440196
27. Hamel Husain, "reverse-eng-site-skill", GitHub. https://github.com/hamelsmu/reverse-eng-site-skill
28. Hamel Husain, post no X "Q: Can I help with evals if I'm not a domain expert?", 2026. https://x.com/hamelhusain?lang=en

---

## Fontes consultadas (lista registrada pela ferramenta de pesquisa)

> Esta lista não faz parte do texto original do relatório. Foi anexada ao salvar o arquivo, a partir das fontes que a Pesquisa Profunda registrou durante a coleta.

1. https://eugeneyan.com/writing/working-with-ai/
2. https://github.com/ai-evals-course/evals-skills
3. https://x.com/HamelHusain/status/2089438973714440196?lang=en
4. https://angelinayang.substack.com/p/when-building-evals-is-a-waste-of
5. https://hamel.dev/blog/posts/evals-faq/why-is-error-analysis-so-important-in-llm-evals-and-how-is-it-performed.html
6. https://hamel.dev/blog/posts/evals-faq/evals-faq.pdf
7. https://hamelhusain.substack.com/p/claudes-new-auto-eval-tool
8. https://hamel.dev/index.xml
9. https://hamel.dev/blog/posts/evals-faq/should-i-practice-eval-driven-development.html
10. https://www.skills.sh/ai-evals-course/evals-skills/write-judge-prompt
11. https://hamel.dev/blog/posts/revenge/
12. https://www.skills.sh/ai-evals-course/evals-skills/validate-evaluator
13. https://hamel-dev.translate.goog/blog/posts/evals-faq/?_x_tr_sl=en&_x_tr_tl=pt&_x_tr_hl=pt&_x_tr_pto=tc
14. https://github.com/eugeneyan/eugeneyan
15. https://ai.engineer/speakers/eugene-yan
16. https://eugeneyan.com/writing/product-evals/
17. https://eugeneyan.com/writing/eval-process/
18. https://github.com/hamelsmu/evals-skills
19. https://www.skills.sh/hamelsmu/evals-skills/error-analysis
20. https://github.com/ai-evals-course/evals-skills/pull/17
21. https://skills.lc/hamelsmu/evals-skills/hamelsmu-evals-skills-skills-write-judge-prompt-skill-md
22. https://www.skills.sh/ai-evals-course/evals-skills/eval-audit
23. https://aiuxplayground.com/skills/eval-audit
24. https://www.skills.sh/ai-evals-course/evals-skills/write-code-eval
25. https://atskills.one/hamelsmu/error-analysis
26. https://hamel.dev/blog/posts/evals-skills/
27. https://github.com/hamelsmu/reverse-eng-site-skill
28. https://github.com/sudosubin/agents.nix/pull/88729
29. https://hamel.dev/blog/posts/eval-smell/
30. https://claude.dev/blog/automating-eval-design-and-hillclimbing/
31. https://hamel.dev/
32. https://parlance-labs.com/blog/posts/auto-evals/
33. https://beyond-desk.com/signal/g-0715
34. https://hamel.dev/notes/llm/ai-product-engineering/evals-error-analysis.html
35. https://hamel.dev/blog/posts/evals-faq/
36. https://eugeneyan.com/writing/
37. https://eugeneyan.com/writing/aligneval/
38. https://eugeneyan.com/
39. https://eugeneyan.com/writing/cybersecurity-evals/
40. https://www.anthropic.com/research/demystifying-evals-for-ai-agents
41. https://developers.openai.com/api/docs/guides/evaluation-best-practices
42. https://github.com/llms-txt-archive/openai-platform/blob/main/api/docs/guides/evaluation-best-practices.md
43. https://www.meetup.com/lean-product/events/316860539/
44. https://maven.com/parlance-labs/evals
45. https://x.com/hamelhusain?lang=en
46. https://hamel.dev/notes/llm/evals/
47. https://aligneval.com/
48. https://hamel.dev/blog/posts/evals-faq/how-many-examples-do-i-need-for-an-eval.html
49. https://www.lennysnewsletter.com/p/advanced-evals-how-to-find-and-fix
