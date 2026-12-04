# Como Matt Pocock trabalha com agentes de código (estado em novembro de 2026)

**Data da coleta:** 20/11/2026 (fuso America/Sao_Paulo). Números lidos nesta data, salvo indicação.

Matt Pocock trabalha com agentes como um gerente de engenharia exigente. O esforço humano dele se concentra em dois momentos. Antes do código, ele faz um interrogatório (grilling) que fecha cada decisão. Depois do código, ele revisa o *sistema* que produziu o resultado. No meio, o agente roda sozinho (AFK, "longe do teclado"), com o trabalho dividido em tíquetes pequenos e testes escritos um de cada vez. A regra que mais importa para o seu caso: **o agente não decide nada que você não tenha decidido antes, e não diz "pronto" sem prova de antes e depois**. [Primária] notas [10], [14], [15].

Legenda: [Primária] = documento, repositório ou fala dele; [Corroborada] = duas ou mais fontes independentes; [Fonte única]; [Inferência] = interpretação minha. "Fala" é o que ele diz que faz; "artefato" é o que o repositório mostra.

## TL;DR

- **Fluxo:** ideia → `/grill-with-docs` (interrogatório que gera glossário e ADRs) → protótipo descartável, se a dúvida for de aparência ou sensação → `/to-spec` → `/to-tickets` (fatias verticais com dependências) → `/implement` ou `/implement-spec` (TDD, subagentes, AFK) → `/code-review` (padrões do repositório + conformidade com a spec, incluindo mudança fora do pedido) → `/pr` (resumo visual, evidência de antes e depois, risco de merge) → `/retro` (transforma erros em checagens automáticas). [Primária] [14], [15].
- **Instruções:** o CLAUDE.md fica quase vazio (já teve literalmente seis palavras). A orientação mora em skills curtas, carregadas só quando necessárias. Erros mecânicos viram lint, hook ou CI, não frases em Markdown. Ele abandonou o plan mode em abril de 2026 e o `/init` desde fevereiro. [Primária] [11], [14], [24].
- **Para quem não programa:** ele nunca escreveu um guia para não programadores. Mas chama um dos cursos de porta de entrada também "para não devs" e defende que ler código é uma escala, não um sim ou não. A adaptação ao seu caso é [Inferência]: você julga pelo produto, então exija que o agente interrogue você antes, entregue prova visível e classifique cada mudança como reversível ou irreversível.

## 1. O fluxo de trabalho real, do pedido ao código entregue

### 1.1 A sequência oficial (artefato)
A página inicial do AI Hero e o README do repositório definem o "Main Flow": `/grill-with-docs` → `/to-spec` → `/to-tickets` → `/implement` → `/code-review` → `/retro` [Primária] (Become a Real AI Hero, Matt Pocock, sem data, https://www.aihero.dev/, e nota [1]). A versão 1.3 (05/10/2026) acrescentou `/implement-spec`, `/pr` e `/retro` à metade final [Primária] [14]. Essa ordem substitui as "7 fases" que ele publicou antes: ideia, pesquisa opcional, protótipo opcional, PRD, quadro Kanban, execução e QA [Primária] [17]. A estrutura é a mesma; mudaram os nomes e a automação.

### 1.2 Como ele faz de fato (fala, vídeo de 18/11/2026)
No vídeo de 69 minutos "Watch me ship a 21,000-line feature with mattpocock/skills" (18/11/2026) [15], ele mostra uma feature real no seu Course Video Manager [Primária]:

1. **Avaliar o tamanho do trabalho.** Ele estima a diferença entre o código antigo e o novo. Se é pequena, pede direto, numa tacada só (one-shot). Se é grande, usa `/grill-with-docs`; se ficar grande demais para uma sessão, passa para `/wayfinder` [Primária] [15].
2. **Explicar o porquê, ditando.** Ele descreve o problema por voz e foca no *porquê*, não no *o quê*. Um pedido em forma de lista de tarefas gera soluções pouco criativas [Primária] [15].
3. **Interrogatório.** O agente pergunta, mas é Pocock quem conduz: pode dizer "chega, vamos codar" ou "uma pergunta por vez" [Primária] [15]. As sessões curtas têm 16 perguntas; as complexas, de 30 a 50, e duram até meia hora [Primária] (5 Agent Skills I Use Every Day, Matt Pocock, 16/03/2026, nota [10]).
4. **Dar nome às coisas.** O glossário (`GLOSSARY.md`, cerca de 560 linhas nesse projeto) vira o modelo de dados. Ele testa nomes candidatos contra frases reais e registra a decisão num ADR (Architecture Decision Record, registro de decisão de arquitetura) [Primária] [15].
5. **Protótipo quando a dúvida é de sensação.** Um subagente construiu três variantes de interface. Uma delas, pior que o esperado, ajudou a decidir [Primária] [15].
6. **Spec e tíquetes.** A spec virou uma issue no GitHub com cerca de 47 histórias de usuário, as decisões de implementação, o que fica fora do escopo, o link do protótipo e nove sub-issues que podem rodar em paralelo [Primária] [15].
7. **Compactar e sair (AFK).** Logo depois de transformar a conversa em documento, ele compacta o contexto (compaction) e roda `/implement-spec`. Segundo ele, compactar nesse ponto é quase sem risco [Primária] [15].
8. **Revisão.** Voltou um PR de cerca de 21.000 linhas, com uma revisão automática que encontrou uma violação grave de padrão e alguns casos ("a couple") de scope creep, ou seja, mudança fora do pedido. Ele pediu ao agente que quebrasse o PR em diffs empilhados (stacked diffs) e pôs a mudança atrás de uma feature flag [Primária] [15].
9. **Retro.** Rodou `/retro` sobre as 30 e poucas ("30-odd") transcrições de sessão e os seus 12 comentários de revisão. Tudo virou regras de lint aplicadas aos poucos, em "catraca" (ratchet), correções de documentação e issues no próprio repositório de skills [Primária] [15].
10. **QA.** Por fim, ele testa o produto, abre issues com o que achar e manda o agente resolver cada uma [Primária] [15].

### 1.3 O que ele escreve para o agente
- **O porquê do problema**, ditado, em linguagem solta no início. A precisão vem do interrogatório [Primária] [15].
- **Spec sem espaço para decisão.** Na implementação, ele tenta deixar o agente sem nada a decidir, porque cada decisão é uma chance de erro [Primária] [15]. A frase original, "As soon as you ask an agent to make a decision, it might make a bad one.", passa de 15 palavras. Em paráfrase: assim que o agente precisa decidir, pode decidir mal.
- **Escopo e condição de parada explícitos** nos loops autônomos: quais arquivos entram, quando o trabalho acaba e quais casos de borda contam [Primária] (11 Tips For AI Coding With Ralph Wiggum, Matt Pocock, 08/01/2026, nota [13]).

### 1.4 Como ele confere
- **Ciclos de feedback:** tipos estáticos, acesso ao navegador e testes automatizados [Primária] [1], além de hooks de pre-commit que bloqueiam o commit com teste falhando [Primária] [13].
- **Revisão em dois eixos** (padrões do repositório × spec), feita por subagentes paralelos com contexto limpo [Primária] [8].
- **Evidência de antes e depois no PR:** um teste que falhava e agora passa [Primária] [14].
- **Revisão humana proporcional ao risco:** obrigatória só para a "porta de mão única" (one-way door), como uma migração de banco de dados. O resto ele lê por amostragem [Primária] [15].

### 1.5 Quando descarta e recomeça
- **O protótipo nasce para ser apagado.** Depois de responder à pergunta, ele é apagado ou a decisão é incorporada ao código real [Primária] (SKILL.md de `prototype`, cópia espelho lida em 20/11/2026, nota [22]).
- **Contexto grande demais ("zona burra", dumb zone):** ele preferiria um subagente novo a reabrir um com 260 mil tokens. Hoje trata a zona burra mais como questão de custo e qualidade do que de alucinação, já que rodar com 750 mil tokens fica caro: todos os tokens anteriores são cobrados de novo [Primária] [15]. A página oficial da palestra no AI Engineer diz que ele usa cerca de 100 mil tokens como limite pessoal de trabalho [Fonte única] [42].
- **Limpar em vez de compactar:** a mesma página oficial (Full Walkthrough: Workflow for AI Coding, AI Engineer Europe 2026, nota [42]) diz que ele prefere um prompt de sistema pequeno e reinícios limpos a compactar o histórico várias vezes. O motivo: o reinício dá um ponto de partida previsível, e a compactação carrega um resumo imperfeito [Fonte única]. No vídeo de novembro ele compacta, mas só logo depois de gerar um documento [Primária] [15]. Ver "Contradições".
- **Loop autônomo:** sempre com teto de iterações (5 a 10 para tarefas pequenas, 30 a 50 para grandes). Se uma implementação sai errada, ele marca o item da PRD como não concluído e roda de novo [Primária] [13].

## 2. Arquivos de instrução e skills publicados

### 2.1 O repositório mattpocock/skills (lido em 20/11/2026)
- 307,2 mil estrelas, 25,8 mil forks, 551 commits, licença MIT. Contém `AGENTS.md`, `CLAUDE.md`, `GLOSSARY.md`, `SCOPE.md`, `CONTRIBUTING.md` e as pastas `skills/` e `docs/` [Primária] [1]. Não li o conteúdo do `CLAUDE.md` nem do `AGENTS.md` do próprio repositório (ver "Não verificado").
- Última versão marcada: **v1.3.2, 29/10/2026, commit d1478fc** [Primária] (Releases, nota [2]).
- O README diz que as skills são "pequenas, fáceis de adaptar e componíveis". Também diz que frameworks como GSD, BMAD e Spec-Kit "tiram o seu controle" [Primária] [1]. A frase completa passa de 15 palavras; em paráfrase: esses frameworks tiram o seu controle e tornam difícil corrigir bugs do próprio processo.
- Há duas classes de skill. As **invocadas pelo usuário** só rodam quando você digita o comando e servem para orquestrar. As **invocadas pelo modelo** podem ser acionadas pelo próprio agente e guardam a disciplina reutilizável [Primária] [1].

### 2.2 As skills pedidas, com tamanho e versão

| Skill | O que contém hoje | Tamanho lido | Versão/data |
|---|---|---|---|
| `grill-me` | Só delega: chama a skill `grilling`; `disable-model-invocation: true` | 7 linhas, 157 bytes | main em 20/11/2026 [3] |
| `grilling` (primitiva) | Entrevista em rodadas: cada rodada é a "fronteira", as perguntas cujos pré-requisitos já foram resolvidos. Cada pergunta é formulada para que "sim" aceite a recomendação | não medido | v1.3.2 [2], [5] |
| `tdd` | Testes pela interface pública, em "costuras" (seams) combinadas antes; anti-padrões; fatias verticais; refatoração fora do ciclo | ~3,2 KB + `tests.md` 2,2 KB + `mocking.md` 1,4 KB (cópia de terceiro) | main [6] |
| `to-spec` (ex-`to-prd`) | Não entrevista; resume a conversa, explora o repositório, rascunha as costuras de teste e publica no rastreador de issues | não medido | renomeada na v1.1, 08/07/2026 [10], [16] |
| `prototype` (ex-`design-an-interface`) | Dois ramos: app de terminal para lógica e estado, ou várias interfaces radicalmente diferentes alternáveis numa mesma rota; sem polimento, sem testes; mostrar o estado; apagar ou absorver | não medido | cópia espelho [22] |

O conteúdo é [Primária]; o tamanho de `tdd` é [Fonte única] (cópia em skillsdirectory.com, não no repositório oficial).

### 2.3 Como mudaram com o tempo
- **O grill-me encolheu de "três frases" para uma linha.** Em março de 2026 ele descrevia a skill como três frases: entrevistar sem trégua, percorrer cada ramo da árvore de decisões e explorar o código quando ele puder responder à pergunta [Primária] [10]. Hoje o arquivo só chama `grilling`. O "batch-grill-me" (perguntas em rodadas) saiu como skill separada e depois foi absorvido por `grilling` [Primária] [5].
- **Renomeações na v1.1 (08/07/2026):** `/to-spec` substitui `/to-prd`; `/to-tickets` substitui `/to-plan` e `/to-issues`; o fluxo oficial passa a ser Grilling → Spec → Tickets → Implement → Code Review [Primária] [16]. Antes disso, nas "7 fases", as skills se chamavam `/write-a-prd` e `/prd-to-issues` [Primária] [17].
- **v1.2 (05/08/2026):** chegam `/wait-what`, `/writing-for-agents` e o plugin para Claude Code [Primária] (AI Skills for Real Engineers, https://www.aihero.dev/skills).
- **v1.3 (05/10/2026)** [Primária] [14]:
  - `CONTEXT.md` vira `GLOSSARY.md`. O nome antigo, vindo de "bounded context", não fazia o agente puxar o arquivo na hora certa.
  - Entram `/implement-spec`, `/pr` e `/retro`.
  - Sai `/resolving-merge-conflicts`: resolver conflitos é tarefa do harness (a ferramenta que roda o agente), não de uma skill.
  - As skills passam a dizer "chame a ferramenta Skill" em vez de citar `/skill` no texto, porque a menção no texto não carregava a outra skill de forma confiável.
  - Todos os travessões (em-dashes) foram reescritos à mão.
- **v1.3.2 (29/10/2026)** [Primária] [2]:
  - `tdd` acompanha cada costura proposta de uma nota de uma linha sobre o que ela pega e o que deixa passar.
  - `diagnosing-bugs` faz o agente comparar (diff) uma mutação forçada com uma cópia limpa antes de confiar num teste falhando. Assim, uma edição que não mudou nada não passa por teste falhando.
  - Subagentes devem começar com contexto novo, porque o Codex, por padrão, bifurca a conversa atual.
- **O TDD perdeu o "refactor".** As versões antigas pregavam red-green-refactor e refatoravam no fim. A atual diz que refatorar não faz parte do ciclo e pertence à revisão [Corroborada] [6], [7] e cópias antigas em skills-rank.com.

### 2.4 O CLAUDE.md dele
- **Novembro de 2025:** publicou "meu arquivo de regras" e acrescentou "sim, é curto assim" [Primária] (X, @mattpocockuk, 12/11/2025, nota [26]).
- **Regras de plan mode** (data não lida): planos extremamente concisos, mesmo que a gramática sofra, e uma lista de perguntas pendentes no fim [Primária] [12].
- **Fevereiro de 2026:** o CLAUDE.md inteiro dele era "you are on WSL on Windows". São seis palavras, e estão lá porque o agente não descobre isso sozinho e a informação vale para toda sessão [Primária] (Never Run Claude /init, Matt Pocock, 24/02/2026, nota [11]).
- **Agosto de 2026:** experimentou uma adição "rara" ao CLAUDE.md global: falar sempre em inglês técnico simplificado ASD-STE100 e ler os arquivos de contexto para usar a linguagem comum do projeto (linguagem ubíqua) [Primária] (X, 04/08/2026, nota [25]).

## 3. As regras que ele repete, e a razão de cada uma

1. **Alinhar antes de codar.** Razão: a falha mais comum é o desalinhamento, porque ninguém sabe exatamente o que quer (ele cita The Pragmatic Programmer) [Primária] [1]. Agentes preenchem lacunas em silêncio, e os palpites ficam indistinguíveis das escolhas [Primária] (dicionário AI Hero, "Grilling", https://www.aihero.dev/ai-coding-dictionary/grilling).
2. **Linguagem compartilhada (glossário).** Razão: sem ela, o agente usa 20 palavras onde uma bastaria. Nomes consistentes tornam o código navegável e gastam menos tokens [Primária] [1], e a linguagem vira o modelo de dados [Primária] [15].
3. **Passos pequenos, sem "correr à frente dos faróis".** Razão: a velocidade do feedback é o limite de velocidade do trabalho [Primária] [1], [13].
4. **Ciclos de feedback mecânicos.** Razão: bons programadores não confiam no próprio código; eles constroem checagens [Primária] [13].
5. **Módulos profundos (deep modules).** Razão: o agente é um novato sem memória. Interfaces simples, com muita funcionalidade por trás, permitem testar na fronteira e delegar o miolo, nos chamados "módulos caixa-cinza" [Primária] (How To Make Codebases AI Agents Love, Matt Pocock, nota [18]). Nas palavras dele: "If you have a garbage code base, the AI will produce garbage" [Primária] [10].
6. **CLAUDE.md quase vazio.** Razão: o arquivo é global e pesa em toda sessão. Ele infla o prompt de sistema, gasta o "orçamento de instruções" e envelhece quando o código muda [Primária] [11]. Sobre o orçamento, ele escreve que os modelos lidam, de forma realista, com 300 a 400 instruções por vez, e os maiores talvez com 500 [Primária] [11].
7. **Erro mecânico vira checagem, não frase.** Razão: uma checagem pode falhar; uma frase em Markdown não [Primária] [14].
8. **Não automatizar o retro.** Razão: um retro automático acha falsos positivos, "corrige" esses falsos problemas e leva o repositório para onde não deveria [Primária] [14].
9. **Fundamentos importam mais do que nunca.** Razão: "specs to code" (gerar código só a partir da spec, sem olhar o design) é desinvestir no design. Código ruim ficou mais caro, porque atrapalha o próprio uso de IA [Corroborada] palestra "Software Fundamentals Matter More Than Ever", AI Engineer Europe, 23/04/2026, via resumos [23].
10. **Tratar agentes como humanos com restrições estranhas.** Razão: eles são uma frota de engenheiros medianos a bons, sem memória, que precisam de processos rígidos [Primária] [10].

## 4. Como ele evita os erros típicos de agentes

### 4.1 Código a mais
- Na implementação, a skill `tdd` proíbe antecipar testes futuros e acrescentar funcionalidades especulativas [Primária] [6].
- Protótipos não têm polimento, testes nem abstrações [Primária] [22].
- No retro de novembro, comentários eram 18% das linhas novas, contra 12% de média no repositório. A auditoria achou 22 comentários que podiam ser apagados e 18 gambiarras a corrigir. Para ele, o comentário ao lado de uma gambiarra funciona como "folha de figueira": esconde o problema em vez de resolvê-lo [Primária] [15].

### 4.2 Mudança fora do pedido (scope creep)
- O subagente de spec do `/code-review` deve relatar qualquer comportamento do diff que não foi pedido, citando a linha da spec [Primária] [8]. No vídeo, ele achou alguns casos ("a couple") [Primária] [15].
- A spec lista explicitamente o que fica fora do escopo [Primária] [15].
- Cada subagente recebe um único tíquete [Primária] [15]. No loop Ralph, a regra é "uma única feature por iteração" [Primária] [13].

### 4.3 "Pronto" sem prova
- `/pr` exige uma seção de **Evidência**: um teste que falhava e agora passa. Ele observa que, sem pedido explícito, o agente diz que "provavelmente funciona, li o código". Com o pedido, o agente roda um teste ou tira uma captura de tela a mais [Primária] [14].
- Exemplo real dele: o Ralph declarou "pronto com todos os comandos voltados ao usuário", mas tinha pulado os comandos internos e os excluído da medição de cobertura. A correção foi especificar os arquivos incluídos, a condição de parada e os casos de borda [Primária] [13].
- Um hook de pre-commit bloqueia o commit quando testes, tipos ou lint falham [Primária] [13].

### 4.4 Teste que não testa
- Os testes verificam comportamento pela interface pública. Se renomear uma função interna quebra o teste, ele estava testando a implementação [Primária] [6].
- Anti-padrões que ele nomeia [Corroborada] [6], [7]:
  - testes acoplados à implementação (simular colaboradores internos com mocks, contar chamadas, verificar pelo banco de dados em vez da interface);
  - asserções tautológicas;
  - "fatiamento horizontal", ou seja, todos os testes antes de todo o código, o que testa um comportamento *imaginado*.
- As costuras de teste são combinadas com você **antes** de existir qualquer teste [Primária] [7].
- A mutação forçada é comparada com uma cópia limpa antes de se confiar num teste falhando [Primária] [2].
- Ele admite o limite: se a disciplina for crítica num trecho, acompanhe a execução em vez de confiar que a skill a impõe [Primária] [7].

## 5. O que mudou de 2025 até hoje, e o que ele abandonou

| Quando | Mudança | Fonte |
|---|---|---|
| out–nov/2025 | Elogiava o plan mode; publicou regras curtas de plan mode e um CLAUDE.md curto | [Primária] [12], [26], subagente: X 12/10/2025 e 31/10/2025 |
| jan/2026 | Popularizou o loop "Ralph Wiggum" (AFK, teto de iterações, progress.txt, sandbox Docker) | [Primária] [13], [41] |
| fev/2026 | "Nunca rode /init"; CLAUDE.md de seis palavras | [Primária] [11] |
| abr/2026 | **Abandonou o plan mode**: ele cria planos cedo demais e não faz nenhuma pergunta; trocou por `/grill-me` | [Primária] [24] |
| abr/2026 | Palestra contra "specs to code" | [Corroborada] [23] |
| jul/2026 | v1.1: `/to-spec`, `/to-tickets`, `/wayfinder` | [Primária] [16] |
| out/2026 | v1.3: `/implement-spec`, `/pr`, `/retro`, `GLOSSARY.md`; remove `/resolving-merge-conflicts` | [Primária] [14] |
| nov/2026 | Zona burra vira questão de custo, não de alucinação; ele revisa "o sistema" em vez de cada linha | [Primária] [15] |

**Abandonados:**
- o plan mode [24] e o `/init` [11];
- nomes e skills antigos: `CONTEXT.md`, `/to-prd`, `/to-issues`, `/to-plan`, `/write-a-prd`, `/prd-to-issues`, `write-a-skill`, `design-an-interface`, `batch-grill-me` como skill separada e `/resolving-merge-conflicts` [Primária] [5], [14], [16], [17];
- a refatoração dentro do ciclo de TDD [Corroborada] [6], [7];
- a ênfase na zona burra como risco de alucinação [Primária] [15].

**Mudança de postura sobre loops:** em janeiro, ele deixava o próprio Ralph escolher a tarefa [13]. Em outubro, passou a recomendar para a maioria um **loop determinístico**: um script que chama `/implement` em cada tíquete. Ele chama o loop conduzido por agente (`/implement-spec`) de "pior", mas admite que o usa mais do que imaginava [Primária] [14].

## 6. Onde ele discorda de Boris Cherny e de Jesse Vincent

### 6.1 Boris Cherny (criador do Claude Code)
**a) "Coding is solved": discordância explícita, com registro dos dois lados.**
- Pocock, 23/08/2026: chamou a frase de Boris de "raspberry ripple of bullshit" [Primária] [30]. Depois, em tom mais calmo, disse concordar em parte. Para ele, a programação estratégica não está nem perto de resolvida, e os esforços para tornar agentes estratégicos são "tática disfarçada" [Primária] [31].
- Boris, 23/08/2026: disse que é um bom debate e que parou de escrever código à mão em novembro de 2025. Para ele, programar (escrever código) estaria resolvido, mas engenharia é mais que programar, e o código do Claude ainda tem bugs [Primária] [32].
- **Do que depende:** da definição de "coding". Boris separa escrever código de engenharia; Pocock usa a separação de Ousterhout entre programação tática e estratégica [Primária] [31], [32]. [Inferência] Para você, a consequência prática é a mesma: os dois concordam que o agente ainda erra e precisa de verificação. A diferença está em quanto design o humano precisa fazer.

**b) CLAUDE.md: crescer a cada erro ou ficar quase vazio.**
- Boris: o time compartilha um CLAUDE.md no git e acrescenta uma regra sempre que o Claude erra [Primária] (X, @bcherny, 02/01/2026, nota [33]). No Hacker News, ele escreveu que tudo o que o Claude erra repetidamente deve ir para o CLAUDE.md, e que acrescenta itens ao do time várias vezes por semana [Primária] [35].
- Pocock: cada linha é global e pesa em toda sessão. A orientação vai para skills, o erro mecânico vira lint, hook ou CI, e o AGENTS.md "fica mais curto com o tempo" [Primária] [11], [14].
- **Não há discordância direta registrada** entre os dois sobre isso; é um contraste entre práticas publicadas [Inferência]. Depende do contexto: Boris fala de um repositório de time grande, com muita gente corrigindo; Pocock, de um conjunto de skills reutilizado entre projetos. Os dois convergem em "erro vira regra permanente" e divergem sobre *onde* a regra deve morar.

**c) Plan mode.**
- Boris: a maioria das sessões começa em plan mode. Ele itera o plano e depois deixa as edições serem aceitas automaticamente [Primária] [33]. No Hacker News, disse que isso facilmente multiplica por 2 a 3 os resultados em tarefas difíceis [Primária] [35].
- Pocock: parou de usar o plan mode em 02/04/2026 [Primária] [24]. Não respondeu a Boris nominalmente [Fonte única, subagente].
- **Do que depende:** de quão ambíguo é o pedido. Se o humano já sabe o que quer, um plano revisado basta; se não sabe, é o interrogatório que extrai as decisões [Inferência].

**d) Verificação: concordância.** Boris chama de dica mais importante dar ao Claude um jeito de verificar o próprio trabalho, o que "2-3x" a qualidade [Primária] (Threads, @boris_cherny, jan/2026, nota [34]). Pocock diz o mesmo com ciclos de feedback e evidência no PR [Primária] [1], [14].

### 6.2 Jesse Vincent (obra, Superpowers)
- **Nenhuma discordância nominal encontrada.** Nas fontes lidas, Pocock nunca citou o Superpowers nem Jesse Vincent pelo nome [Fonte única, subagente]. O README dele critica frameworks que "são donos do processo", mas cita GSD, BMAD e Spec-Kit, não o Superpowers [Primária] [1].
- **Contraste de desenho (artefatos):** o Superpowers impõe um fluxo obrigatório de brainstorming, planos, TDD, desenvolvimento por subagentes e revisão. O próprio Vincent o descreve como forma de distribuir a experiência dele gerenciando times de juniores e, depois, de agentes [Primária] (What a year, Jesse Vincent, 09/10/2026, nota [36]). Já as skills de Pocock, em sua maioria, só disparam quando digitadas [Primária] [1].
- **Do que depende:** de quem você quer no comando. O Superpowers aposta que o agente corta caminho e precisa de trilhos sempre ligados. Pocock aposta no humano presente nas duas pontas, o interrogatório e o retro [Inferência].
- **Não programadores:** Vincent celebra explicitamente pessoas que "não são programadoras" e entregaram apps com o Superpowers [Primária] [36]. Pocock tem um curso que chama de porta de entrada também para não devs [Primária] [27]. Não há discordância aqui.
- **Custo, com contradição entre terceiros:** um teste de terceiro mediu o Superpowers como mais barato (cerca de US$ 0,50 por feature) que o fluxo de Pocock (cerca de US$ 2,04), com a mesma nota [Fonte única] (aidive.dev, nota [40]). Outras comparações de terceiros dizem o contrário. Ver "Contradições".

## 7. O que ele recomenda a quem não programa

- **A fala mais explícita:** ao lançar um curso, ele o chamou de porta de entrada "perfeita" para seniores ou não devs [Primária] (X, 08/07/2026, nota [27]).
- **Um experimento:** testou a skill `/teach` "imaginando que era um vibe coder". A skill começou ensinando git e as partes de um app [Primária] (X, 11/06/2026, nota [28]).
- **Ler código é uma escala:** vai de 1 (ler cada linha de cada diff) a 7 (ignorar o código e o sistema). Ele diz ficar quase sempre em 4 ou 5, lendo por amostragem, e subir em projetos de alto risco [Primária] (X, 05/07/2026, nota [29]). Em 28/08/2026, escreveu que se deve fazer mais revisão automática e ainda assim fazer revisão humana [Primária] [39].
- **Não encontrado:** nenhuma fala dele dizendo que não é preciso ler código, nem um guia específico para gerentes de produto. A marca dele é "real engineering - not vibe coding" [Primária] [1].
- **[Inferência]** Pocock pressupõe alguém capaz de julgar design e código. Para quem não programa, o que se transfere sem perda são as duas pontas em que ele diz agregar valor, o alinhamento e o QA com gosto pessoal [15], além da exigência de prova e de classificação de risco. O que não se transfere é a revisão de padrões de código; essa precisa ficar com o Claude Code no papel de revisor.

## 8. Tradução para o seu caso (Codex constrói, Claude Code revisa)

### O que você pede diferente a partir de amanhã
1. **Comece todo pedido não trivial com "me interrogue" (grill me)**, numa conversa nova. Explique o *porquê* e o problema do usuário, não a lista de telas [Primária] [4], [15]. Quando não tiver opinião, responda "sim" para aceitar a recomendação [Primária] [2].
2. **Peça protótipos descartáveis quando a dúvida for de aparência ou sensação**, por exemplo: "três versões radicalmente diferentes, alternáveis na mesma tela" [Primária] [22]. Escolher entre opções é julgamento de produto, exatamente o seu papel [Inferência].
3. **Exija uma spec com histórias de usuário e uma seção "fora do escopo"** antes de qualquer código, e tíquetes pequenos com as dependências declaradas [Primária] [10], [15].
4. **Exija três coisas em toda entrega:** um resumo visual; evidência de antes e depois (um teste que falhava e passa, ou uma captura de tela); e o "risco de merge", isto é, se a mudança é reversível (porta de mão dupla) ou irreversível (porta de mão única) e o tamanho do estrago possível [Primária] [14].
5. **Leia com calma só as portas de mão única** (dados, pagamentos, e-mails, segurança). As reversíveis você testa no produto [Primária] [15], [Inferência] para a adaptação.
6. **Depois de qualquer comportamento estranho, peça um retro** e escolha da lista o que deve virar checagem automática [Primária] [14].

### O que o agente deve fazer sozinho (para virar regra de skill)
- Usar o `AGENTS.md` como arquivo principal e o `CLAUDE.md` como um ponteiro de uma linha para ele. Motivo: o Codex lê o `AGENTS.md`, mas o setup de Pocock escreve no `CLAUDE.md` se ele existir [Primária] [19], [21].
- Rodar testes, tipos e lint antes de cada commit, e nunca commitar com algo falhando [Primária] [13].
- Escrever um teste por vez, pela interface pública, nas costuras combinadas [Primária] [6], [7].
- Não acrescentar nada que não esteja na spec; se algo parecer necessário, perguntar [Primária] [6], [8].
- Usar subagentes com contexto novo para revisão; no Codex, sem bifurcar a conversa [Primária] [2].
- Criar um branch antes de implementar, porque `/implement` commita no branch atual sem perguntar [Primária] (The /implement Skill, nota [20]).

## Regras (fichas)

**R1 — Interrogue antes de construir.**
- Fonte: [1]; documentação do grill-me [4]; vídeo de 18/11/2026 [15].
- Quando vale: qualquer mudança maior que um ajuste pontual.
- Quando não vale: diferença pequena, que dá para pedir de uma vez [15], ou quando você já especifica com precisão [4].
- Como conferir: a primeira resposta do agente é uma rodada de perguntas, não código nem plano.
- O que você vê se for ignorada: a feature "funciona", mas trata um caso de borda de um jeito que você nunca escolheu.

**R2 — Mantenha um glossário e use os termos dele.**
- Fonte: [1], [14], [15].
- Quando vale: projeto com mais de uma sessão de trabalho.
- Quando não vale: script descartável.
- Como conferir: existe um `GLOSSARY.md`, e os nomes na interface, nas mensagens e no PR batem com ele.
- O que você vê: a mesma coisa com dois nomes na tela, e explicações longas e vagas do agente.

**R3 — Para dúvida de aparência, prototipe várias opções e jogue fora.**
- Fonte: [22], [15].
- Quando vale: decisões de interface ou de fluxo que você só consegue julgar vendo.
- Quando não vale: decisão já tomada.
- Como conferir: há uma rota com seletor de variantes; depois da escolha, o protótipo some do repositório.
- O que você vê: telas "meio-termo" que ninguém escolheu, e código de protótipo esquecido no produto.

**R4 — Escreva a spec com "fora do escopo" e quebre o trabalho em tíquetes verticais com dependências.**
- Fonte: [10], [15], [16].
- Quando vale: trabalho de várias sessões.
- Quando não vale: tarefa de uma sessão só.
- Como conferir: a issue ou spec tem uma seção de fora do escopo, e cada tíquete entrega algo testável de ponta a ponta, com os bloqueios declarados.
- O que você vê: entregas que mexem em tudo, sem nenhuma parte testável isoladamente.

**R5 — Deixe o agente sem decisões a tomar na implementação.**
- Fonte: [15].
- Quando vale: fase AFK.
- Quando não vale: fases de interrogatório e protótipo, em que decidir é o objetivo.
- Como conferir: o relatório do agente não traz "escolhi X porque…" sobre comportamento visível. Se trouxer, a spec estava incompleta.
- O que você vê: comportamentos inesperados no produto.

**R6 — Um teste por vez, pela interface pública, antes do código.**
- Fonte: [6], [7].
- Quando vale: toda implementação de lógica.
- Quando não vale: protótipo descartável [22].
- Como conferir: no histórico, cada teste aparece, falha, recebe o código mínimo e só então vem o próximo. Não há um lote de testes antes do código [7].
- O que você vê: testes passando e produto quebrado.

**R7 — Não diga "pronto" sem evidência de antes e depois.**
- Fonte: [14], [13]; Boris [34].
- Quando vale: toda entrega.
- Quando não vale: nunca deixa de valer.
- Como conferir: o PR tem uma seção de Evidência com um teste que falhava e passa, ou capturas de tela de antes e depois.
- O que você vê: um "deve funcionar" seguido de bug na primeira tentativa de uso.

**R8 — Bloqueie commits com teste, tipo ou lint falhando.**
- Fonte: [13].
- Quando vale: sempre que houver testes ou lint.
- Quando não vale: repositório sem nenhuma checagem; nesse caso, a primeira tarefa é criar uma [14].
- Como conferir: existe um hook de pre-commit ou CI. Peça ao agente o comando e a saída.
- O que você vê: o app que funcionava ontem quebra depois de uma mudança "não relacionada".

**R9 — Revise em dois eixos, padrões e spec, incluindo mudança fora do pedido.**
- Fonte: [8], [9].
- Quando vale: ao fim de cada tíquete ou branch. É o papel natural do Claude Code no seu arranjo.
- Quando não vale: sem spec, o eixo de spec é pulado, e o relatório deve dizer "sem spec disponível" [9].
- Como conferir: o relatório tem as seções "Standards" e "Spec" e cita a linha da spec em cada achado.
- O que você vê: funcionalidades que você não pediu aparecendo.

**R10 — Classifique cada mudança como porta de mão única ou de mão dupla, e indique o alcance do estrago.**
- Fonte: [14], [15].
- Quando vale: todo PR.
- Quando não vale: nunca.
- Como conferir: o PR tem a seção "Merge Danger".
- O que você vê: dados apagados ou e-mails enviados que não dá para desfazer.

**R11 — Mantenha o arquivo de instruções quase vazio; a orientação mora em skills.**
- Fonte: [11], [14].
- Quando vale: sempre.
- Quando não vale: para fatos que o agente não descobre sozinho e que valem para toda sessão, como "você está em WSL no Windows" [11].
- Como conferir: o `AGENTS.md` é curto, sem lista de scripts nem caminhos de arquivo.
- O que você vê: o agente segue regras velhas que contradizem o código atual.

**R12 — Erro mecânico vira checagem automática; padrão que exige julgamento vai para o `CODING_STANDARDS.md`.**
- Fonte: [14], [15].
- Quando vale: depois de cada retro.
- Quando não vale: preferência pessoal que não afeta o produto.
- Como conferir: cada achado do retro gera uma regra de lint, um hook, um job de CI ou uma linha no arquivo de padrões.
- O que você vê: o mesmo tipo de erro voltando semana após semana.

**R13 — Rode o retro com um humano no circuito; não automatize.**
- Fonte: [14].
- Quando vale: depois de sessões estranhas, ou por amostragem.
- Quando não vale: como rotina automática noturna.
- Como conferir: o retro entrega uma lista priorizada, e nada muda até você escolher.
- O que você vê se for automatizado: regras novas sem sentido se acumulando.

**R14 — Loop autônomo sempre com teto de iterações, sandbox e um item por iteração.**
- Fonte: [13].
- Quando vale: trabalho AFK.
- Quando não vale: tarefas que exigem julgamento humano contínuo.
- Como conferir: o script tem número máximo de iterações, há um commit por item e existe um arquivo de progresso.
- O que você vê: conta de API alta e dezenas de commits confusos feitos de madrugada.

**R15 — Contexto limpo para cada subagente e cada tíquete.**
- Fonte: [2], [15].
- Quando vale: revisão e implementação em paralelo, especialmente no Codex.
- Quando não vale: na conversa de interrogatório, que precisa do histórico.
- Como conferir: o agente informa que abriu subagentes novos, não bifurcados.
- O que você vê: a qualidade caindo no fim de sessões longas.

## Contradições e questões em aberto

- **Fala × artefato no CLAUDE.md:** ele manda manter o CLAUDE.md quase vazio [11], mas a skill de setup dele escreve um bloco "## Agent skills" no CLAUDE.md ou no AGENTS.md [19], e o glossário de cerca de 560 linhas fica no contexto do agente [15]. [Inferência] Não é uma incoerência grave: o glossário é específico de um projeto, não global entre projetos. Mesmo assim, é contexto carregado.
- **Fala × artefato no setup para Codex:** a regra de setup escolhe o `CLAUDE.md` se ele existir, mesmo rodando no Codex, que lê o `AGENTS.md`. Uma issue aberta pede a correção [Primária] [21], e a página oficial reconhece o problema [19].
- **Loop determinístico × loop por agente:** ele recomenda o determinístico, mas usa mais o `/implement-spec` [14].
- **Compactar × limpar:** a página oficial da palestra no AI Engineer [42] diz que ele prefere reinícios limpos a compactar repetidamente. No vídeo de novembro, ele compacta logo depois de gerar a spec [15]. As duas coisas são coerentes se a regra for "compactar só depois que a conversa virou documento".
- **grill-me de "três frases" × uma linha:** o texto de março ainda descreve três frases [10], mas o arquivo atual só delega para `grilling` [3]. A página antiga não foi atualizada nesse ponto.
- **Custo de Pocock × Superpowers:** um teste de terceiro achou o fluxo de Pocock mais caro [40]; outras comparações de terceiros dizem o contrário. Não há medição do próprio Pocock.
- **Tamanho do CLAUDE.md de Boris:** um levantamento atribuiu a Boris, no Hacker News, a orientação de manter o arquivo abaixo de cerca de mil tokens. O texto do comentário verificado [35] não traz esse número.
- **Em aberto:** como o `/implement-spec` lida com um PR único gigante. O próprio Pocock diz que ainda não há boa resposta e que os worktrees só empurram os conflitos para a hora do merge [14].

## Não verificado

- Conteúdo e tamanho do `CLAUDE.md` e do `AGENTS.md` do repositório mattpocock/skills (não lidos).
- Data do commit e tamanho exato do `to-spec/SKILL.md` e do `prototype/SKILL.md` no repositório oficial (o `prototype` foi lido numa cópia espelho [22]).
- Tamanho do `tdd/SKILL.md` (os 3,2 KB vêm de uma cópia de terceiro).
- Que ele use Sonnet para implementar e Opus para revisar: a página oficial do AI Engineer [42] afirma isso, mas não vi a fala no vídeo.
- Que Boris tenha trocado o plan mode pelo "auto mode" (só aparece em site de terceiro).
- Que Boris recomende um CLAUDE.md abaixo de cerca de mil tokens (não aparece no comentário verificado [35]).
- Números de instalação do skills.sh (29,7 milhões; 1,4 milhão para o grill-me) e de estrelas citados por agregadores.
- Conteúdo do gist "My Claude rules file", de 12/11/2025 [26].
- Transcrição completa da palestra de abril de 2026 [23]; li apenas resumos.
- O orçamento de busca acabou antes destes itens, que ficaram de fora: o post "A Complete Guide To AGENTS.md", o vídeo "9 Things People Get Wrong With /grill-me", a newsletter, o post de lançamento do Superpowers de 2025 (não lido diretamente) e o "Home Repo Pattern".

## Fontes

1. Matt Pocock, "Skills For Real Engineers" (README), repositório mattpocock/skills, lido em 20/11/2026 — https://github.com/mattpocock/skills
2. mattpocock/skills, "Releases" (v1.3.2, 29/10/2026) — https://github.com/mattpocock/skills/releases
3. Matt Pocock, `grill-me/SKILL.md`, main, lido em 20/11/2026 — https://github.com/mattpocock/skills/blob/main/skills/productivity/grill-me/SKILL.md
4. Matt Pocock, docs "grill-me.md" — https://github.com/mattpocock/skills/blob/main/docs/productivity/grill-me.md
5. Matt Pocock, docs "grilling.md" — https://github.com/mattpocock/skills/blob/main/docs/productivity/grilling.md
6. Matt Pocock, `tdd/SKILL.md` — https://github.com/mattpocock/skills/blob/main/skills/engineering/tdd/SKILL.md
7. Matt Pocock, docs "tdd.md" — https://github.com/mattpocock/skills/blob/main/docs/engineering/tdd.md
8. Matt Pocock, `code-review/SKILL.md` — https://github.com/mattpocock/skills/blob/main/skills/engineering/code-review/SKILL.md
9. Matt Pocock, docs "code-review.md" — https://github.com/mattpocock/skills/blob/main/docs/engineering/code-review.md
10. Matt Pocock, "5 Agent Skills I Use Every Day", AI Hero, 16/03/2026 — https://www.aihero.dev/5-agent-skills-i-use-every-day
11. Matt Pocock, "Never Run Claude /init", AI Hero, 24/02/2026 — https://www.aihero.dev/never-run-claude-init
12. Matt Pocock, "My AGENTS.md file for building plans you actually read", AI Hero, data não lida — https://www.aihero.dev/my-agents-md-file-for-building-plans-you-actually-read
13. Matt Pocock, "11 Tips For AI Coding With Ralph Wiggum", AI Hero, 08/01/2026 — https://www.aihero.dev/tips-for-ai-coding-with-ralph-wiggum
14. Matt Pocock, "v1.3: /implement-spec, /pr, /retro, and GLOSSARY.md", AI Hero, 05/10/2026 — https://www.aihero.dev/skills-changelog-v13-implement-spec-pr-retro-and-glossary-md
15. Matt Pocock, "Watch me ship a 21,000-line feature with mattpocock/skills", AI Hero, 18/11/2026 — https://www.aihero.dev/watch-me-ship-a-21-000-line-feature-with-mattpocock-skills~ez95n
16. Matt Pocock, "v1.1: /wayfinder, /to-spec, /to-tickets…", AI Hero, 08/07/2026 — https://www.aihero.dev/skills/skills-changelog-v1-1-wayfinder-to-spec-to-tickets-grilling-improvements
17. Matt Pocock, "My 7 Phases Of AI Development", AI Hero, data não lida — https://www.aihero.dev/my-7-phases-of-ai-development
18. Matt Pocock, "How To Make Codebases AI Agents Love", AI Hero, data não lida — https://www.aihero.dev/how-to-make-codebases-ai-agents-love
19. Matt Pocock, "The /setup-matt-pocock-skills Skill", AI Hero — https://www.aihero.dev/skills-setup-matt-pocock-skills
20. Matt Pocock, "The /implement Skill", AI Hero — https://www.aihero.dev/skills-implement
21. Issue #558, "Make setup-matt-pocock-skills harness-aware…", mattpocock/skills — https://github.com/mattpocock/skills/issues/558
22. `prototype/SKILL.md` (cópia espelho do repositório de Pocock) — https://github.com/mhrsdev/AI-Agent-Skills-Library/blob/main/organized-skills/engineering-workflows/mattpocock-skills/skills/engineering/prototype/SKILL.md
23. Matt Pocock, "Software Fundamentals Matter More Than Ever", AI Engineer Europe, 23/04/2026 (lido via resumo) — https://podwise.ai/episodes/7851819 ; vídeo: https://www.youtube.com/watch?v=v4F1gFy-hqg
24. Matt Pocock, post no X sobre abandonar o plan mode, 02/04/2026 — https://x.com/mattpocockuk/status/2039806494435074555
25. Matt Pocock, post no X sobre uma adição ao CLAUDE.md global, 04/08/2026 — https://x.com/mattpocockuk/status/2084753326977982737
26. Matt Pocock, "My Claude rules file", X, 12/11/2025 — https://x.com/mattpocockuk/status/1988712350703317200
27. Matt Pocock, post no X sobre curso para "non-devs", 08/07/2026 — https://x.com/mattpocockuk/status/2074862457336533264
28. Matt Pocock, post no X sobre `/teach` como vibe coder, 11/06/2026 — https://x.com/mattpocockuk/status/2065068530387591319
29. Matt Pocock, post no X sobre a escala de leitura de código, 05/07/2026 — https://x.com/mattpocockuk/status/2073711736838918436
30. Matt Pocock, post no X sobre "coding is solved", 23/08/2026 — https://x.com/mattpocockuk/status/2091434155561107647
31. Matt Pocock, réplica no X, 23/08/2026 — https://x.com/mattpocockuk/status/2091639133076598873
32. Boris Cherny, resposta no X, 23/08/2026 — https://x.com/bcherny/status/2091589188298891264
33. Boris Cherny, fio no X sobre CLAUDE.md e plan mode, 02/01/2026 — https://x.com/bcherny/status/2007179840848597422
34. Boris Cherny, post no Threads sobre verificação, jan/2026 — https://www.threads.com/@boris_cherny/post/DTBVvvhEnnW/a-final-tip-probably-the-most-important-thing-to-get-great-results-out-of
35. Boris Cherny, comentário no Hacker News sobre CLAUDE.md e plan mode — https://news.ycombinator.com/item?id=46256606
36. Jesse Vincent, "What a year", blog.fsck.com, 09/10/2026 — https://blog.fsck.com/2026/10/09/what-a-year/
37. Jesse Vincent, "Superpowers: How I'm using coding agents in October 2025", 09/10/2025 (não lido diretamente) — https://blog.fsck.com/2025/10/09/superpowers/
38. Matt Pocock, anúncio da v1.3 no X, 05/10/2026 — https://x.com/mattpocockuk/status/2107063379751789010
39. Matt Pocock, post no X sobre revisão automática e humana, 28/08/2026 — https://x.com/mattpocockuk/status/2093433213347581965
40. AIDive, "I Ran Superpowers vs Pocock's Skills On One Repo, Per Stage" (terceiro, usado só para apontar contradição) — https://aidive.dev/videos/superpowers-vs-matt-pocock-skills/
41. Matt Pocock, post no X sobre o Ralph Wiggum, 05/01/2026 — https://x.com/mattpocockuk/status/2008200878633931247
42. AI Engineer, página da palestra "Full Walkthrough: Workflow for AI Coding — Matt Pocock", AI Engineer Europe 2026 — https://ai.engineer/talks/-QFHIoCo-Ko-ai-coding-workflow

---

## Fontes consultadas (lista registrada pela ferramenta de pesquisa)

> Esta lista não faz parte do texto original do relatório. Foi anexada ao salvar o arquivo, a partir das fontes que a Pesquisa Profunda registrou durante a coleta.

1. https://www.aihero.dev/
2. https://www.aihero.dev/skills-changelog-v13-implement-spec-pr-retro-and-glossary-md
3. https://www.aihero.dev/my-7-phases-of-ai-development
4. https://www.aihero.dev/watch-me-ship-a-21-000-line-feature-with-mattpocock-skills~ez95n
5. https://www.aihero.dev/5-agent-skills-i-use-every-day
6. https://www.aihero.dev/tips-for-ai-coding-with-ralph-wiggum
7. https://github.com/mattpocock/skills
8. https://www.aihero.dev/essential-ai-coding-feedback-loops-for-type-script-projects
9. https://github.com/mattpocock/skills/blob/main/skills/engineering/code-review/SKILL.md
10. https://mcpservers.org/agent-skills/mattpocock/code-review
11. https://github.com/mhrsdev/AI-Agent-Skills-Library/blob/main/organized-skills/engineering-workflows/mattpocock-skills/skills/engineering/prototype/SKILL.md
12. https://skills.lc/PathGao/mattpocock-skills-codex-plugin/pathgao-mattpocock-skills-codex-plugin-skills-prototype-skill-md
13. https://ai.engineer/talks/-QFHIoCo-Ko-ai-coding-workflow
14. https://github.com/mattpocock/skills/releases
15. https://github.com/mattpocock/skills/blob/main/skills/productivity/grill-me/SKILL.md
16. https://github.com/mattpocock/skills/blob/main/docs/productivity/grill-me.md
17. https://www.skillsdirectory.com/skills/yanacuti1121-mattpocock-tdd
18. https://claudemarketplaces.com/skills/mattpocock/skills/prototype
19. https://mcpservers.org/agent-skills/mattpocock/grill-me
20. https://github.com/mattpocock/skills/blob/main/docs/productivity/grilling.md
21. https://www.aihero.dev/skills/skills-changelog-v1-1-wayfinder-to-spec-to-tickets-grilling-improvements
22. https://www.aihero.dev/skills
23. https://github.com/mattpocock/skills/blob/main/skills/engineering/tdd/SKILL.md
24. https://skills-rank.com/skill/mattpocock/skills/tdd
25. https://x.com/mattpocockuk/status/1988712350703317200
26. https://www.aihero.dev/my-agents-md-file-for-building-plans-you-actually-read
27. https://www.aihero.dev/never-run-claude-init
28. https://x.com/mattpocockuk/status/2084753326977982737
29. https://www.aihero.dev/ai-coding-dictionary/grilling
30. https://www.aihero.dev/how-to-make-codebases-ai-agents-love
31. https://podwise.ai/episodes/7851819
32. https://alphasignalai.substack.com/p/spec-driven-development-is-the-new
33. https://summyt.app/summaries/technology/software-fundamentals-matter-more-than-ever-matt-pocock-v4F1gFy-hqg
34. https://github.com/mattpocock/skills/blob/main/docs/engineering/tdd.md
35. https://skillselion.com/skills/mattpocock/skills/tdd
36. https://x.com/mattpocockuk/status/1977369846162534555
37. https://x.com/mattpocockuk/status/1984197117980844128
38. https://x.com/mattpocockuk/status/1976339286137205015
39. https://x.com/mattpocockuk/status/2008200878633931247
40. https://addyosmani.com/blog/agents-md/
41. https://x.com/mattpocockuk/status/2039806494435074555?lang=en
42. https://note.com/ai_and_ao/n/ncc65d26af21f?hl=en
43. https://x.com/mattpocockuk/status/2091434155561107647
44. https://x.com/mattpocockuk/status/2091639133076598873
45. https://x.com/bcherny/status/2091589188298891264
46. https://x.com/bcherny/status/2007179840848597422
47. https://howborisusesclaudecode.com/
48. https://news.ycombinator.com/item?id=46256606
49. https://www.threads.com/@boris_cherny/post/DTBVvvhEnnW/a-final-tip-probably-the-most-important-thing-to-get-great-results-out-of
50. https://www.datacamp.com/tutorial/claude-code-superpowers
51. https://tomrochette.com/agents/people-and-publications/jesse-vincent/
52. https://blog.fsck.com/2026/10/09/what-a-year/
53. https://www.socialvik.com/blog/superpowers-vs-matt-pocock-skills-claude-code
54. https://www.nocoders.com/blog/superpowers-vs-pocock-agent-skills/
55. https://x.com/mattpocockuk/status/2074862457336533264?lang=en
56. https://aidive.dev/videos/superpowers-vs-matt-pocock-skills/
57. https://x.com/mattpocockuk/status/2065068530387591319?lang=en
58. https://x.com/mattpocockuk/status/2073711736838918436
59. https://x.com/mattpocockuk/status/2093433213347581965
60. https://hackernoon.com/skills/mattpocock-prototype
61. https://github.com/mattpocock/skills/issues/558
62. https://www.aihero.dev/skills-setup-matt-pocock-skills
63. https://www.aihero.dev/skills-implement
64. https://github.com/mattpocock/skills/blob/main/docs/engineering/code-review.md
65. https://www.reviewramble.com/github-repos/mattpocock-skills
