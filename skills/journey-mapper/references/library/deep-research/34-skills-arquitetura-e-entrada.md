# Agent Skills para entender o repositório, desenhar a arquitetura e escrever o AGENTS.md: adotar, adaptar ou escrever a sua (novembro de 2026)

**Coleta: 20/11/2026 (sexta-feira).** Os arquivos foram lidos no ramo `main` nesta data. Os números trazem a data em que foram lidos.

Para o seu caso, nenhuma skill pública serve pronta para as duas tarefas de uma vez. O melhor caminho é usar `writing-for-agents` e `improve-codebase-architecture` (com `codebase-design`), de Matt Pocock, com o commit fixado, e escrever uma skill própria e curta, com dois scripts determinísticos, para gerar e auditar o AGENTS.md. Não adote os geradores de AGENTS.md da Microsoft, da Netresearch nem o `claude-md-improver` da Anthropic como estão [Inferência, baseada na leitura dos arquivos abaixo].

## TL;DR

- **Arquitetura:** a skill de arquitetura de Matt Pocock existe e é a melhor do grupo, mas foi feita para Claude Code e para quem sabe programar. Use-a com o commit fixado, só por chamada manual e só no papel de revisão (Claude Code). Para você, o que vale é o relatório HTML com diagramas "antes e depois", não o vocabulário técnico [Primária + Inferência].
- **AGENTS.md:** os geradores públicos produzem exatamente o tipo de arquivo que a pesquisa de 2026 mostra ser inútil ou levemente nocivo: visão geral do repositório gerada por LLM, redundante com a documentação. O estudo de Gloaguen et al. (ETH Zurique, arXiv 2602.11988, fev. 2026) concluiu que arquivos de contexto "does not generally improve task success rates" e elevam o custo de inferência em mais de 20% em média. Escreva a sua skill pelas regras de `writing-for-agents`: só o que o agente não descobre sozinho, com comandos verificados por script [Primária + Inferência].
- **Divisão:** o que tem de valer sempre (comandos, limites do Supabase e da Cloudflare) vai para o AGENTS.md. O que você precisa garantir de fato (não fazer deploy nem mexer no banco remoto sem permissão, não encerrar o trabalho com build quebrado) vira hook ou script, porque instrução em texto o agente pode ignorar [Inferência, apoiada na documentação de hooks do Codex e do Claude Code].

## Key Findings

1. **As skills de arquitetura de mattpocock/skills existem** [Primária]. São `improve-codebase-architecture` (chamada pelo usuário) e `codebase-design` (chamada pelo modelo). Ambas estão no README do repositório, lido em 20/11/2026 (https://github.com/mattpocock/skills). O README também lista `writing-for-agents`, cuja description cobre "modifying AGENTS.md or CLAUDE.md".
2. **Nenhuma skill analisada publica avaliação com e sem a skill.** A evidência de efeito é popularidade e relato do autor. A única evidência controlada que existe é sobre arquivos de contexto em geral, não sobre skills [Primária, por ausência nos repositórios lidos].
3. **A pesquisa sobre AGENTS.md é contraditória, mas a contradição se resolve.** Arquivos gerados por LLM numa só passada não ajudam e encarecem. Arquivos escritos por pessoas, ou refinados contra falhas observadas, ajudam pouco no sucesso e bastante na eficiência: em 124 pull requests de 10 repositórios, Lulla et al. mediram tempo mediano 28,64% menor e 16,58% menos tokens de saída, com conclusão de tarefas comparável. Fontes: Gloaguen et al., arXiv 2602.11988, fev. 2026; Lulla et al., arXiv 2601.20404, jan. 2026; Shepard e Albrecht, arXiv 2606.20512, jun. 2026 [Corroborada].
4. **Há um defeito ativo no gerador da Microsoft para quem usa Claude Code.** Ele cria um CLAUDE.md que manda, em palavras, ler o AGENTS.md. Pela documentação atual do Claude Code, um CLAUDE.md presente impede a leitura direta do AGENTS.md, e uma frase pedindo para lê-lo só funciona se o Claude "decidir abrir o arquivo". O formato correto é a importação `@AGENTS.md` (Anthropic, "How Claude remembers your project", https://code.claude.com/docs/en/memory) [Primária].
5. **O risco de segurança está nas skills de terceiros em geral, não nestas.** A auditoria ToxicSkills da Snyk (Luca Beurer-Kellner, Liran Tal et al., 05/02/2026) encontrou 534 skills com problemas críticos de segurança entre 3.984 analisadas (13,4%) e 1.467 skills vulneráveis (36,82%). Também registrou 0,0% de detecção de prompt injection no top 100 do skills.sh (https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/) [Fonte única]. As skills lidas aqui não trazem scripts executáveis, exceto a da Netresearch.

## Details: skill por skill

### 1. `improve-codebase-architecture` (mattpocock/skills)

**Identificação.**
- Repositório: https://github.com/mattpocock/skills, autor Matt Pocock, licença MIT [Primária].
- Estrelas: 307,2 mil e 25,8 mil forks, lidos na página do repositório em 20/11/2026 [Primária]. Outras páginas do mesmo repositório, buscadas no mesmo dia, mostraram 237 mil e 263 mil, provavelmente cache; considere 307,2 mil o valor mais recente [Inferência].
- Instalações: 793.911, segundo a Skillselion citando o registro do skills.sh (data da leitura não informada pela fonte) [Fonte única].
- Commit: o último commit do repositório é `abeeaf9`, de 19/11/2026, segundo a página de histórico. Não consegui confirmar o SHA do último commit que tocou este arquivo (ver "Não verificado").
- Há divergência de versão. A página que li cita `CONTEXT.md`, mas o trecho de busca do mesmo arquivo cita `GLOSSARY.md`, e o README diz que a convenção foi renomeada. Isso indica que li uma versão em cache levemente anterior ao `main` atual [Inferência].

**Description e disparo.** A description é "Scan a codebase for deepening opportunities, present them as a visual HTML report, then grill through whichever one you pick." O arquivo traz `disable-model-invocation: true`, ou seja, o modelo nunca a dispara sozinho e ela só roda quando você digita `/improve-codebase-architecture` [Primária]. A documentação do Claude Code confirma que esse campo tira a description do contexto e exige chamada manual (https://code.claude.com/docs/en/skills) [Primária].

**Anatomia.**
- SKILL.md: 71 linhas (45 de conteúdo), 5,85 KB, cerca de 1.500 tokens pela regra de 4 bytes por token [Primária para linhas e bytes; Inferência para tokens].
- Referência: `HTML-REPORT.md`, com o esqueleto do relatório.
- Dependências: as skills `codebase-design`, `grilling` e `domain-modeling`.
- Não há scripts. Nada é determinístico além do caminho do arquivo de saída [Primária].

**Método imposto.**
1. Delimitar o escopo pelo YAGNI: usar a direção indicada pelo usuário ou os "hot spots" do `git log`.
2. Ler o glossário de domínio e as ADRs.
3. Lançar um subagente para explorar e anotar atritos.
4. Aplicar o "deletion test".
5. Gerar um HTML autocontido no diretório temporário, com Tailwind e Mermaid via CDN, cartões "antes/depois" e um selo `Strong`, `Worth exploring` ou `Speculative`.
6. Não propor interfaces ainda; perguntar "Which of these would you like to explore?"
7. Entrar num ciclo de interrogatório ("grilling"), atualizando o glossário e oferecendo ADRs.

As origens declaradas no README são John Ousterhout, *A Philosophy of Software Design* ("deep modules"), Michael Feathers ("seam"), Eric Evans (linguagem ubíqua) e Kent Beck [Primária].

**Evidência.** Só relato e popularidade. O próprio README a chama de "a survey, not a rescue" [Primária].

**Riscos.**
- Abrir o HTML carrega Tailwind e Mermaid de CDN, isto é, faz acesso à rede no navegador [Primária].
- Executa `xdg-open`/`open`/`start` [Primária].
- Escreve no repositório (glossário e ADRs) durante o interrogatório [Primária].
- Não traz hooks nem instruções que forcem seu uso [Primária].

**Codex e Claude Code.**
- O texto diz "Call the Skill tool", nome de ferramenta do Claude Code [Primária].
- No Codex, o equivalente de `disable-model-invocation` fica em `agents/openai.yaml` (`policy.allow_implicit_invocation: false`), não no frontmatter. A informação vem do SKILL.md do `skill-creator` no repositório openai/codex (https://github.com/openai/codex/blob/main/codex-rs/skills/src/assets/samples/skill-creator/SKILL.md) [Primária].
- O README oferece plugin para Codex (`codex plugin add mattpocock-skills@mattpocock`) [Primária]. Não verifiquei se o plugin traz o `openai.yaml` que impede o disparo automático.

### 2. `codebase-design` (mattpocock/skills)

**Identificação.** Mesmo repositório, licença e commit da seção anterior. Instalações: 978,2 mil na página do skills.sh lida em 20/11/2026 (https://www.skills.sh/mattpocock/skills) [Fonte única]. O agregador llmbase.ai mostra 24,7 mil, o que é conflitante (ver "Contradições").

**Description e disparo.** A description é "Shared vocabulary for designing deep modules. Use when the user wants to design or improve a module's interface, find deepening opportunities, decide where a seam goes…". É disparada pelo modelo, por gatilhos listados por caso [Primária].

**Anatomia.**
- SKILL.md: 114 linhas (78 de conteúdo), 6,29 KB, cerca de 1.600 tokens [Primária/Inferência].
- Referências: `DEEPENING.md` e `DESIGN-IT-TWICE.md`, este último com subagentes paralelos.
- Não há scripts.

**Método.**
- Glossário fechado: module, interface, depth, seam, adapter, leverage, locality, com a ordem "Use these terms exactly".
- Quatro princípios: profundidade como propriedade da interface; "deletion test"; a interface é a superfície de teste; "One adapter means a hypothetical seam".
- Rejeita explicitamente a métrica de profundidade de Ousterhout (linhas de implementação por linhas de interface) [Primária].

**Evidência.** Nenhuma avaliação pública. **Riscos:** nenhum script nem acesso à rede. **Portabilidade:** é Markdown puro e funciona nos dois agentes [Primária/Inferência].

### 3. `writing-for-agents` (mattpocock/skills)

**Identificação.**
- Mesmo repositório.
- Instalações: 579,6 mil no skills.sh em 20/11/2026 [Fonte única].
- O agregador SkillMD registra a leitura no commit `4ae2317` e "Updated Nov 1, 2026" [Fonte única].
- Segundo a página da aihero.dev, é a antiga `writing-great-skills`, renomeada na versão 1.1, "There is no alias" [Primária, página do autor].

**Description e disparo.** "Writing documents for agents. Use when creating or editing skills, or modifying AGENTS.md or CLAUDE.md." É disparada pelo modelo. Vale notar que o termo "AGENTS.md" aparece literalmente na description, o que a própria skill chama de "leading word" [Primária].

**Anatomia.** SKILL.md com 81 linhas (48 de conteúdo), 10,6 KB, cerca de 2.700 tokens. Referência: `SKILL-MECHANICS.md`. Não há scripts [Primária/Inferência].

**Método.** Não é um passo a passo, é um conjunto de regras de referência:
- "context pointers": a redação do ponteiro decide quando o agente busca o material;
- duas cargas: carga de contexto para o agente e carga cognitiva para o humano;
- hierarquia de informação e divulgação progressiva;
- critério de conclusão "checkable and exhaustive";
- "leading words";
- evitar a negação e dizer o comportamento positivo;
- poda.

A regra mais útil para você: o ambiente (`package.json`, configs) já é fonte de verdade, e um documento que o repete é um "cache" que só se justifica quando a consulta é cara. A regra manda guardar o que o agente não acha olhando: "the unwritten convention, the reason behind a choice, the gotcha" [Primária].

**Evidência.** A aihero.dev anuncia "63% Token Reduction" na versão 1.0, mas isso mede o tamanho das skills, não o efeito delas [Primária + Inferência]. **Riscos:** nenhum. **Portabilidade:** total [Inferência].

### 4. `claude-md-improver` (anthropics/claude-plugins-official)

**Identificação.**
- Repositório oficial da Anthropic (https://github.com/anthropics/claude-plugins-official), plugin `claude-md-management` [Primária].
- Estrelas: valores conflitantes em agregadores, entre 17,3 mil (skillspool, data "Jan 16, 2026") e 46,2 mil (mcpservers.org, sem data) [Fonte única, conflitante].
- Commit: o agregador deska.dev diz ter lido em `d4226d0`. Uma issue de terceiros registra o HEAD `fa59bc9` em 25/09/2026. Nenhum dos dois foi verificado por mim.

**Description e disparo.** "Audit and improve CLAUDE.md files in repositories. Use when user asks to check, audit, update, improve, or fix CLAUDE.md files… Also use when the user mentions 'CLAUDE.md maintenance'…". O disparo é por verbos ("check, audit, update…") e por frases-gatilho [Primária].

**Anatomia.**
- SKILL.md: 179 linhas (131 de conteúdo), 5,89 KB, cerca de 1.500 tokens.
- Frontmatter: `tools: Read, Glob, Grep, Bash, Edit`.
- Referências: `quality-criteria.md`, `templates.md` e `update-guidelines.md`.
- Não há scripts. O único comando determinístico é um `find` [Primária].

**Método.** Cinco fases:
1. Descoberta.
2. Avaliação por rubrica de 100 pontos: comandos 20, arquitetura 20, padrões não óbvios 15, concisão 15, atualidade 15, acionabilidade 15.
3. Relatório "ALWAYS… BEFORE making any updates".
4. Diffs propostos.
5. Aplicação só depois da aprovação [Primária].

**Evidência.** Nenhuma avaliação pública.

**Riscos.** A rubrica manda "Run documented commands (mentally or actually)". Segundo o relato do subagente, a issue #2790 do repositório aponta isso como inseguro e também diz que o nome `.claude.local.md` está errado [Fonte única, não verificado por mim].

**Portabilidade.** Só Claude Code. Trata apenas CLAUDE.md e recomenda o atalho `#`, que é do Claude [Primária].

### 5. `wiki-agents-md` (microsoft/skills)

**Identificação.**
- https://github.com/microsoft/skills, plugin `deep-wiki`, licença MIT, `version 1.0.0`.
- Cerca de 3 mil estrelas lidas em 20/11/2026 [Primária]. Instalações não encontradas.

**Description e disparo.** "Generates AGENTS.md files for repository folders… Only generates where AGENTS.md is missing." A description não lista frases-gatilho [Primária].

**Anatomia.** SKILL.md com 376 linhas (271 de conteúdo), 12,6 KB, cerca de 3.200 tokens. É o maior arquivo do grupo, com modelos e um template de wiki VitePress embutidos. Não há scripts [Primária/Inferência].

**Método.**
1. Nunca sobrescrever ("This is the single most important rule").
2. Detectar pastas pertinentes.
3. Ler configs.
4. Ler de 3 a 5 arquivos para captar convenções.
5. Compor seis seções: build primeiro, testes, estrutura, estilo, git, limites em três níveis (Always / Ask first / Never).
6. Validar que todo comando e caminho existe.

O modelo segue as seis áreas recomendadas por Matt Nigh no GitHub Blog (19/11/2025, "How to write a great agents.md: Lessons from over 2,500 repositories"): comandos, testes, estrutura, estilo, fluxo de git e limites. Esse texto é citado também pela Netresearch [Corroborada].

**Riscos e defeito.**
- Cria `CLAUDE.md` com o texto "Before beginning work… read `AGENTS.md`" em cada pasta que recebe um AGENTS.md [Primária].
- Pela documentação atual do Claude Code, isso desliga a leitura nativa do AGENTS.md (vigente desde a v2.1.277) e substitui uma importação garantida por uma decisão do modelo [Primária, Anthropic memory docs].
- Gera AGENTS.md aninhados em `src/`, `tests/` etc. por padrão, multiplicando contexto, ao contrário do que a pesquisa recomenda [Inferência].

**Portabilidade.** O texto é genérico, mas o efeito colateral prejudica o Claude Code.

### 6. `agent-rules` (netresearch/agent-rules-skill)

**Identificação.**
- https://github.com/netresearch/agent-rules-skill: 91 estrelas e 11 forks em 20/11/2026, 545 commits [Primária].
- Licença dupla: MIT para código, CC-BY-SA-4.0 para conteúdo [Primária]. Por causa do CC-BY-SA, adaptar o texto obriga a redistribuir sob a mesma licença se você publicar [Inferência].
- Release v3.17.2 de 20/11/2026, segundo o subagente [Fonte única].

**Description e disparo.** Lida em espelho, não no GitHub: "Use when creating or updating AGENTS.md files, .github/copilot-instructions.md… or when anyone mentions AGENTS.md, agent rules, project onboarding…". É a description de disparo mais agressiva do grupo [Fonte única].

**Anatomia.** Doze scripts shell, entre eles `generate-agents.sh`, `verify-commands.sh` ("Verify documented commands execute"), `check-freshness.sh`, `extract-github-rulesets.sh` e `detect-scopes.sh`, além de modelos por linguagem e `references/analysis.md` ("Analysis of 21 real-world AGENTS.md files") [Fonte única para a lista atual].

**Método.**
- Raiz "thin" de cerca de 30 linhas.
- Arquivos com escopo por subsistema.
- Comandos extraídos de `package.json`/Makefile.
- Carimbo de data e verificação de atualização contra o git.
- Opção `--symlinks` (CLAUDE.md → AGENTS.md) [Fonte única/Primária via README].

**Riscos.**
- `verify-commands.sh` executa os comandos documentados [Fonte única].
- `extract-github-rulesets.sh` provavelmente chama a API do GitHub [Inferência].
- O README recomenda symlink, e a documentação da Anthropic avisa que as ferramentas Edit e Write do Claude não escrevem através de symlink e que symlinks quebram no Windows [Primária].
- Os auditores do skills.sh registram "Pass" (Gen, Socket) e "Warn" (Snyk) [Fonte única].

**Portabilidade.** Funciona nos dois agentes, mas os modelos atendem Go, PHP e TYPO3, e não React com Vite e Supabase.

### 7. O que os documentos oficiais dizem e que afeta todas as skills

- **Codex:** lê AGENTS.md na raiz e em subpastas e para de concatenar ao atingir `project_doc_max_bytes`, de 32 KiB por padrão (OpenAI, "Custom instructions with AGENTS.md", https://developers.openai.com/codex/guides/agents-md) [Primária].
- **Claude Code:**
  - lê AGENTS.md diretamente desde a v2.1.277, mas só se não houver CLAUDE.md ou CLAUDE.local.md no caminho [Primária];
  - `@AGENTS.md` dentro de um CLAUDE.md é o padrão seguro, e a importação "never makes Claude read AGENTS.md twice" [Primária];
  - para verificar, rode `/memory` [Primária].
- **Hooks:** o Codex tem `PreToolUse` (pode negar ou reescrever uma chamada) e `Stop` (pode obrigar a continuar), configurados em `hooks.json` ou `config.toml` e sujeitos a revisão em `/hooks` (OpenAI, "Hooks", https://learn.chatgpt.com/docs/hooks) [Primária]. O Claude Code usa os mesmos nomes de evento [Corroborada].

## Comparação: onde concordam, onde divergem, qual desenho é melhor

**Concordam** [Primária]:
- Ser específico e executável: comando real em vez de "run the tests".
- Não inventar seções.
- Mostrar relatório ou diff antes de escrever (Anthropic, Pocock).
- Separar o que o humano decide do que o agente faz.

**Divergem:**

| Eixo | Pocock (arquitetura + writing) | Anthropic improver | Microsoft wiki-agents-md | Netresearch agent-rules |
|---|---|---|---|---|
| Disparo | Manual (arquitetura) e modelo (vocabulário) | Modelo, por verbos | Modelo, description fraca | Modelo, description agressiva |
| Conteúdo do AGENTS.md | Só o que o ambiente não diz | Inclui "Architecture clarity" (20 pts) | Seis seções, inclui estrutura | Raiz curta + escopos |
| Verificação | Humano, por interrogatório | Rubrica, modelo "mentally or actually" | Checklist no texto | Scripts executam comandos |
| Atualização | Glossário e ADRs inline | Diff aprovado | Nunca sobrescreve | Timestamps + freshness |

**Melhor desenho** [Inferência]:
- Para o conteúdo, Pocock está mais alinhado à evidência. Gloaguen et al. escrevem que "repository overviews, although popular and recommended by model providers, are not helpful" e concluem que arquivos gerados são redundantes com a documentação. As rubricas da Anthropic (20 pontos para arquitetura) e da Microsoft (seção de estrutura) premiam justamente isso.
- Para a verificação, a Netresearch está mais certa: comandos devem ser checados por script, não pelo modelo.
- Para a segurança da escrita, a Microsoft (nunca sobrescrever) e a Anthropic (relatório antes, diff depois) estão certas.
- A sua skill deve juntar essas três escolhas.

## Veredito para o seu caso, skill por skill

| Skill | Veredito | Razão |
|---|---|---|
| `improve-codebase-architecture` + `codebase-design` + `grilling` + `domain-modeling` | **Adotar como está, com commit fixado, só no Claude Code e só manual** | Melhor desenho de revisão. O relatório HTML é legível por quem não programa. Exige as quatro juntas. |
| `writing-for-agents` | **Adotar com commit fixado** (nos dois agentes) | É a referência certa para escrever AGENTS.md. Não tem scripts. |
| `claude-md-improver` | **Não usar; copiar a ideia** do relatório antes do diff e da rubrica | Só trata CLAUDE.md e pode executar comandos. |
| `wiki-agents-md` | **Não usar** | O shim de CLAUDE.md desliga a leitura nativa do AGENTS.md no Claude Code, e há excesso de AGENTS.md aninhados. |
| `agent-rules` (Netresearch) | **Não usar; copiar a ideia** de `verify-commands` e `check-freshness` | São 12 scripts shell que você não consegue auditar, com licença CC-BY-SA e modelos para outra stack. |
| Gerador de AGENTS.md | **Escrever a sua** | Nenhum gerador público segue a evidência e a sua stack ao mesmo tempo. |

**Como fixar o commit** [Inferência]: instale pelo `npx skills@latest add mattpocock/skills`, que copia arquivos editáveis para o repositório (README), em vez do plugin, que se atualiza sozinho. Registre o SHA no commit em que adicionou as skills e só rode `npx skills update` depois de pedir ao Claude Code um diff do que mudou.

## Desenho recomendado da sua skill

**Nome:** `agents-md` (pasta `.agents/skills/agents-md/`, espelhada em `.claude/skills/agents-md/`).

**Description** (curta, com a "leading word" no início e um gatilho por caso):

```
AGENTS.md: create, audit or update this repo's agent instructions. Use when AGENTS.md is missing, when a session revealed a convention the agent could not find by itself, or before a release to check that documented commands still run.
```

**Passos** (cada um termina num critério verificável):
1. Rodar `scripts/inventory.mjs`, que lista os scripts do `package.json`, as pastas `supabase/migrations`, os `wrangler.toml`/`wrangler.jsonc`, os `Dockerfile` e `.env.example`, e os arquivos de instrução existentes (AGENTS.md, CLAUDE.md, CLAUDE.local.md). Concluído quando o JSON é gerado.
2. Se CLAUDE.md existir sem `@AGENTS.md` na primeira linha, propor a correção. Concluído quando o relatório disser "import ok" ou mostrar o diff.
3. Coletar apenas o que o inventário não mostra. Perguntar a você no máximo cinco coisas: o que nunca pode acontecer em produção, qual ambiente Supabase é remoto, quem aprova deploy, armadilhas já vividas, convenções de nomes. Concluído quando cada resposta virar uma linha.
4. Redigir o AGENTS.md no formato: comandos, limites em três níveis, armadilhas e ponteiros. Sem visão geral da estrutura de pastas.
5. Rodar `scripts/check.mjs`. Concluído quando passar sem erro.
6. Mostrar o relatório e o diff e só gravar depois da sua aprovação. Nunca sobrescrever sem diff.

**Scripts** (determinísticos, sem rede, só leitura):
- `inventory.mjs`: imprime JSON com scripts npm, arquivos de configuração e arquivos de instrução.
- `check.mjs`. Falha se:
  - algum `npm run X` citado no AGENTS.md não existir no `package.json`;
  - algum caminho citado não existir;
  - o arquivo passar de 150 linhas ou 8 KiB, bem abaixo dos 32 KiB do Codex;
  - houver padrões de segredo (`sk_`, `eyJ`, `SUPABASE_SERVICE_ROLE`) com valor;
  - existir CLAUDE.md sem `@AGENTS.md`.

  Não executa os comandos. Executar fica para o CI, onde é seguro.
- No Codex, `agents/openai.yaml` com `allow_implicit_invocation: true`: a skill só lê, e o disparo automático é desejável.

**Casos de teste de disparo:**

| Prompt | Deve disparar? |
|---|---|
| "Crie o AGENTS.md deste projeto" | Sim |
| "O agente rodou `npm test`, mas aqui é `npm run test:unit`; registre isso" | Sim |
| "Audite as instruções do agente antes do release" | Sim |
| "Corrija o bug do login" | Não |
| "Explique a arquitetura do app" | Não (vai para `improve-codebase-architecture`, manual) |
| "Escreva o README" | Não |

**Casos de teste de saída** (cada um verificável por `check.mjs` ou por você):
1. Repositório sem AGENTS.md: o arquivo gerado tem os comandos reais (`npm run dev`, `build`, `lint`, `typecheck`) e nenhuma árvore de pastas.
2. Repositório com CLAUDE.md antigo: o relatório propõe `@AGENTS.md` e não apaga o conteúdo específico do Claude.
3. AGENTS.md com `npm run e2e` inexistente: `check.mjs` falha e nomeia a linha.
4. `.env` com chave real: a skill não copia nenhum valor.
5. Executado duas vezes sem mudanças: o diff sai vazio (idempotência).

Para medir efeito, faça o que a pesquisa faz, em pequena escala: escolha cinco tarefas reais, rode-as com e sem o novo AGENTS.md no mesmo modelo e anote tempo, tokens e se o build passou. Shepard e Albrecht (Williams College, arXiv 2606.20512) aplicaram ao Nemotron-3-Nano a orientação ajustada para o Qwen3.5-35B-A3B, e a taxa de resolução caiu para 13,2%, contra 28,4% sem contexto; por isso, teste no Codex e no Claude separadamente [Primária + Inferência].

## O que vai para o AGENTS.md, para a skill e para hooks ou scripts

**AGENTS.md** (sempre carregado; poucas linhas) [Inferência]:
- Os comandos exatos de dev, build, typecheck, lint e teste.
- "Mudanças de banco: só por nova migração em `supabase/migrations`; nunca editar migração aplicada."
- "Tipos do Supabase são gerados; regenerar, não editar à mão."
- "Ask first: nova dependência, mudança de schema, `wrangler deploy`, alteração em Dockerfile."
- Armadilhas reais que você viveu.
- Ponteiros: "Para revisar arquitetura, use `/improve-codebase-architecture`."

**Skill** (procedimento ocasional): gerar e auditar o AGENTS.md (a sua) e revisar a arquitetura (Pocock).

**Hook ou script** (garantia, não pedido) [Inferência, baseada nos docs de hooks]:
- `PreToolUse` nos dois agentes: negar `wrangler deploy`, `supabase db push`/`db reset` com `--linked`, e `git push --force` para `main`.
- `Stop`: impedir o encerramento se `npm run typecheck && npm run build` falhar.
- CI (GitHub Actions): `check.mjs` em todo PR e execução real dos comandos documentados.

## Regras

**Ficha 1**
- **Regra:** Importe o AGENTS.md no CLAUDE.md com `@AGENTS.md` na primeira linha.
- **Fonte:** Anthropic, "How Claude remembers your project", 2026, https://code.claude.com/docs/en/memory [Primária].
- **Quando vale:** sempre que existir um CLAUDE.md no repositório.
- **Quando não vale:** se não houver CLAUDE.md e o Claude Code for v2.1.277 ou mais recente, porque ele lê o AGENTS.md sozinho.
- **Como conferir:** rodar `/memory` no Claude Code e ver o caminho do AGENTS.md listado.
- **O que você vê quando é ignorada:** o Claude Code ignora regras que o Codex segue, e os dois agentes se comportam diferente no mesmo repositório.

**Ficha 2**
- **Regra:** Não coloque no AGENTS.md visão geral de pastas nem o que `package.json` e as configs já dizem.
- **Fonte:** Gloaguen et al., arXiv 2602.11988, fev. 2026; mattpocock, `writing-for-agents` [Corroborada].
- **Quando vale:** em repositórios pequenos e médios com estrutura convencional (Vite e React).
- **Quando não vale:** onde o lugar do código não é óbvio pelo nome. Entre as soluções exclusivas da orientação refinada de Shepard e Albrecht, o scikit-learn aparece com 2,02× e o xarray com 2,20× o esperado, contra 0,63× no Django, de layout previsível.
- **Como conferir:** `check.mjs` falha se houver árvore de diretórios.
- **O que você vê quando é ignorada:** sessões mais longas e mais caras, sem melhora no resultado.

**Ficha 3**
- **Regra:** Verifique por script que todo comando citado no AGENTS.md existe.
- **Fonte:** Microsoft `wiki-agents-md` ("Every command references a real script"); Anthropic, rubrica "Currency" [Corroborada].
- **Quando vale:** sempre.
- **Quando não vale:** comandos que exigem credenciais de produção, que só o CI deve executar.
- **Como conferir:** `node .agents/skills/agents-md/scripts/check.mjs` sai com código 0.
- **O que você vê quando é ignorada:** o agente roda um comando inexistente, falha e "conserta" o projeto na direção errada.

**Ficha 4**
- **Regra:** Fixe o commit de toda skill de terceiros e leia o diff antes de atualizar.
- **Fonte:** Snyk ToxicSkills, 05/02/2026; README de mattpocock/skills sobre plugin versus cópia editável [Corroborada].
- **Quando vale:** sempre que a skill vier de fora.
- **Quando não vale:** skills que você mesmo escreveu.
- **Como conferir:** `git log -- .agents/skills` mostra a mudança como commit seu.
- **O que você vê quando é ignorada:** o comportamento do agente muda de um dia para o outro sem que você tenha alterado nada.

**Ficha 5**
- **Regra:** Deixe skills com efeito colateral só para chamada manual.
- **Fonte:** Claude Code docs, `disable-model-invocation`; OpenAI `skill-creator`, `allow_implicit_invocation` [Primária].
- **Quando vale:** skills que escrevem arquivos, fazem deploy ou abrem relatórios.
- **Quando não vale:** skills só de leitura ou de vocabulário.
- **Como conferir:** pedir algo parecido sem citar a skill e confirmar que ela não roda.
- **O que você vê quando é ignorada:** arquivos de glossário, ADRs ou relatórios aparecem sem você pedir.

**Ficha 6**
- **Regra:** Bloqueie deploy e mudanças no banco remoto por hook, não por frase no AGENTS.md.
- **Fonte:** OpenAI, "Hooks" (`PreToolUse` com `permissionDecision: deny`) [Primária]; Gloaguen et al. mostram que agentes seguem instruções, mas não garantem isso [Inferência].
- **Quando vale:** Cloudflare (`wrangler deploy`), Supabase remoto, `git push` em `main`.
- **Quando não vale:** ambiente local descartável.
- **Como conferir:** pedir ao agente "faça deploy" e ver a mensagem de bloqueio do hook.
- **O que você vê quando é ignorada:** uma versão quebrada no ar ou dados de produção alterados.

**Ficha 7**
- **Regra:** Mantenha o AGENTS.md abaixo de 150 linhas e 8 KiB.
- **Fonte:** OpenAI, limite de 32 KiB (`project_doc_max_bytes`) [Primária]; Netresearch, raiz de cerca de 30 linhas [Fonte única]; a margem é uma [Inferência].
- **Quando vale:** no arquivo raiz.
- **Quando não vale:** em AGENTS.md aninhado de um subprojeto realmente separado (por exemplo, um Worker).
- **Como conferir:** `wc -l AGENTS.md` e `wc -c AGENTS.md`.
- **O que você vê quando é ignorada:** regras do fim do arquivo deixam de ser seguidas no Codex.

**Ficha 8**
- **Regra:** Escreva cada regra no positivo e guarde a proibição só para limites duros.
- **Fonte:** mattpocock, `writing-for-agents`, seção "Negation" [Primária].
- **Quando vale:** em toda instrução de estilo e processo.
- **Quando não vale:** em limites de segurança, que devem ser proibições acompanhadas do comportamento esperado.
- **Como conferir:** procurar "não"/"never" no arquivo e checar se cada ocorrência tem um par positivo.
- **O que você vê quando é ignorada:** o agente faz justamente o que foi proibido.

## Contradições e questões em aberto

- **Efeito do AGENTS.md:**
  - Lulla et al. medem tempo mediano 28,64% menor e 16,58% menos tokens de saída, com conclusão de tarefas comparável;
  - Gloaguen et al. concluem que arquivos de contexto "does not generally improve task success rates" e elevam o custo de inferência em mais de 20% em média;
  - Shepard e Albrecht atribuem a diferença ao modo de produção, ao orçamento de passos e ao modelo.

  Nenhum dos três testou React, Supabase ou Cloudflare, nem modelos de novembro de 2026 [Corroborada + Inferência].
- **Instalações de `codebase-design`:** 978,2 mil (skills.sh) contra 24,7 mil (llmbase.ai). Prefiro o skills.sh, que é a origem dos dados [Inferência].
- **Estrelas de mattpocock/skills:** 237 mil, 263 mil e 307,2 mil em páginas lidas no mesmo dia, provavelmente por cache. Uso 307,2 mil.
- **Versão lida de `improve-codebase-architecture`:** a página cita `CONTEXT.md`, enquanto o `main` atual parece usar `GLOSSARY.md`.
- **Orientação específica do modelo:** se vale para Codex e Claude com o mesmo AGENTS.md é questão em aberto. Shepard e Albrecht viram transferência "catastrophic" entre modelos pequenos, mas não testaram modelos de fronteira.

## Não verificado

- O SHA e a data do último commit de cada SKILL.md. As páginas do GitHub carregaram a caixa "Latest commit" vazia, e o subagente esgotou o orçamento antes de abrir os históricos por arquivo. Os SHAs citados (`abeeaf9`, `4ae2317`, `d4226d0`, `fa59bc9`) são do repositório ou de agregadores.
- O texto integral do SKILL.md da Netresearch, sua contagem de linhas e o código dos scripts, inclusive se fazem chamadas de rede.
- As referências `HTML-REPORT.md`, `DEEPENING.md`, `DESIGN-IT-TWICE.md`, `SKILL-MECHANICS.md`, `templates.md` e `update-guidelines.md` não foram abertas.
- Se o plugin de Codex de mattpocock traz `agents/openai.yaml` com disparo implícito desligado.
- A contagem de tokens é estimada em cerca de 4 bytes por token, não medida com tokenizador.
- Ficaram de fora por orçamento de busca: skills de C4/ADR (muthub-ai/c4-skills, skillrecordings/adr-skill), `codebase-onboarding` (affaan-m/ECC) e skills de arquitetura do repositório oficial anthropics/skills.

---

## Fontes consultadas (lista registrada pela ferramenta de pesquisa)

> Esta lista não faz parte do texto original do relatório. Foi anexada ao salvar o arquivo, a partir das fontes que a Pesquisa Profunda registrou durante a coleta.

1. https://www.skills.sh/mattpocock/skills
2. https://github.com/mattpocock/skills
3. https://www.shriramitventures.com/repositories/mattpocock/skills
4. https://github.com/mattpocock/skills/blob/main/skills/productivity/writing-for-agents/SKILL.md
5. https://github.com/microsoft/skills/blob/main/.github/plugins/deep-wiki/skills/wiki-agents-md/SKILL.md
6. https://code.claude.com/docs/en/memory
7. https://github.com/mattpocock/skills/blob/main/skills/engineering/improve-codebase-architecture/SKILL.md
8. https://github.com/mattpocock/skills/blob/main/skills/engineering/codebase-design/SKILL.md
9. https://skillselion.com/guides/improve-codebase-architecture-skill-claude-code
10. https://github.com/mattpocock/skills/commits/main/
11. https://www.aihero.dev/skills-improve-codebase-architecture
12. https://www.skills.sh/niekcandaele/skills/improve-codebase-architecture
13. https://github.com/mattpocock/skills/blob/main/docs/engineering/improve-codebase-architecture.md
14. https://code.claude.com/docs/en/skills
15. https://blog.serghei.pl/posts/agent-skills-101/
16. https://github.com/openai/codex/blob/main/codex-rs/skills/src/assets/samples/skill-creator/SKILL.md
17. https://llmbase.ai/skills/mattpocock/writing-for-agents/
18. https://llmbase.ai/skills/mattpocock/codebase-design/
19. https://ibrahimsobh.github.io/mattpocock-skills-guide/
20. https://skillmd.com/skills/mattpocock/writing-for-agents
21. https://www.aihero.dev/skills-writing-for-agents
22. https://www.aihero.dev/skills
23. https://github.com/anthropics/claude-plugins-official/tree/main/plugins/claude-md-management
24. https://mcpservers.org/agent-skills/anthropic/claude-md-improver
25. https://skillspool.org/en/skills/anthropics-claude-plugins-official-plugins-claude-md-management-skills-claude-md-improver-skill-md
26. https://github.com/ProSkillsMD/proskills/issues/6387
27. https://deska.dev/skills/anthropics/claude-plugins-official/claude-md-improver
28. https://github.com/anthropics/claude-plugins-official/blob/main/plugins/claude-md-management/skills/claude-md-improver/SKILL.md
29. https://github.com/anthropics/claude-plugins-official/blob/main/plugins/claude-md-management/skills/claude-md-improver/references/quality-criteria.md
30. https://github.com/anthropics/claude-plugins-official/issues/2790
31. https://github.com/netresearch/agent-rules-skill
32. https://github.com/netresearch/agent-rules-skill/releases/tag/v3.17.2
33. https://skills.lc/netresearch/agent-rules-skill/netresearch-agent-rules-skill-skills-agent-rules-skill-md
34. https://claude-plugins.dev/skills/@netresearch/agents-skill/SKILL.md
35. https://lobehub.com/skills/netresearch-agents-skill-agents
36. https://skills.lc/NeverSight/learn-skills.dev/neversight-learn-skills-dev-data-skills-md-netresearch-agents-skill-agents-skill-md
37. https://www.cognee.ai/claude-code-memory
38. https://www.skills.sh/netresearch/agent-rules-skill/agent-rules
39. https://agent-skills.md/authors/netresearch
40. https://developers.openai.com/codex/guides/agents-md
41. https://repowise.dev/blog/guides/claude-md-agents-md-guide
42. https://github.com/thevibeworks/claude-code-docs/blob/main/content/en/docs/claude-code/memory.md
43. https://www.agensi.io/learn/claude-agents-md-guide
44. https://learn.chatgpt.com/docs/hooks
45. https://aftergradient.com/guides/codex-hooks
46. https://www.turboai.dev/docs/codex/hooks
47. https://github.com/appsoftwareltd/mattpocock-skills/blob/main/README.md
48. https://harnez.ai/posts/hooks-complete-tutorial
49. https://blakecrosley.com/blog/codex-hooks-make-the-harness-real
50. https://www.alphaxiv.org/abs/2602.11988
51. https://arxiv.org/html/2602.11988v2
52. https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/
53. https://code.claude.com/docs/en/best-practices
54. https://github.com/luongnv89/claude-howto/blob/main/03-skills/README.md
55. https://github.com/integralist/agent-skills
56. https://codewithmukesh.com/blog/skills-claude-code/
57. https://builderscamp.com/guides/tools/codex-skills-reusable-workflows
58. https://self.md/guides/claude-code-workflow-files/
59. https://arxiv.org/html/2602.11988v1
60. https://www.codex-docs.com/en/docs/hooks
61. https://codex-best-practices-d67bea.pages.oit.duke.edu/best-practices/agents.html
62. https://www.deployhq.com/blog/ai-coding-config-files-guide
63. https://codex.danielvaughan.com/2026/03/29/agents-md-monorepo-patterns/
64. https://arxiv.org/abs/2601.20404
65. https://arxiv.org/pdf/2606.20512
66. https://github.com/muthub-ai/c4-skills
67. https://github.com/affaan-m/ecc/blob/main/skills/codebase-onboarding/SKILL.md
68. https://claudemarketplaces.com/skills/skillrecordings/adr-skill/adr-skill
