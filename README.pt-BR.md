# journey-mapper

**Seu produto inteiro numa página só. Cada tela, rota de API, tabela, chamada de IA e fornecedor, no caminho que o seu cliente percorre — e cada peça só enche com prova.**

Uma skill para agentes de IA: Claude Code, Claude, Codex e qualquer agente que leia `SKILL.md`. Você aponta para um repositório, uma pasta, a transcrição de uma reunião ou o seu Jira, e recebe de volta uma página que qualquer pessoa do time entende.

[English](README.md) · [Demo ao vivo](https://haroldsneto07.github.io/journey-mapper/?lang=pt)

[![Veja o filme: o ticket CRUMB-11 diz que está pronto, mas nada no código manda SMS](docs/assets/film-poster.jpg)](https://haroldsneto07.github.io/journey-mapper/film.html)

**[Veja o filme](https://haroldsneto07.github.io/journey-mapper/film.html)** — 46 segundos, em inglês com legendas em inglês. O Jira dizia que o lembrete por SMS estava pronto. No código não tinha nada.

---

No dia 27 de novembro eu sentei com um agente na frente do repositório de um produto de verdade e fiz uma pergunta só: o que está pronto de verdade?

Eu não leio código. As respostas honestas moram em pull requests, em tickets e em arquivos que eu não sei abrir. Todo relatório de status que chegava pra mim era a impressão de alguém.

Então a gente desenhou. Os passos do cliente em cima, da esquerda para a direita. Embaixo, cada peça do sistema no passo em que o cliente precisa dela pela primeira vez. Cada peça é uma caixinha d'água que enche conforme avança: planejada, em andamento, construída, no ar. Um clique abre a ficha — como funciona, quais tecnologias, por que foram escolhidas, quais arquivos, e linhas de código de verdade.

E uma regra da qual eu não abro mão: a caixa só enche com prova. Um pull request mesclado. O estado real de um ticket. Alguém que abriu o site no ar e anotou o que viu. Nunca "acho que está pronto".

Esse mapa virou o `journey-mapper`.

![O mapa de um app de padaria: cada peça do sistema no passo do cliente, como uma caixa d'água que enche conforme o nível](docs/assets/journey.png)

Clique numa peça e o mapa acende do que ela precisa e o que precisa dela. Um botão encaixa o produto inteiro na tela.

## Dê o que você tiver

Quase ninguém tem tudo num lugar só. O journey-mapper aceita o que você tiver, sozinho ou misturado:

- **Um repositório**, no seu computador ou num link do GitHub, GitLab ou Bitbucket. Ele mesmo clona, lê telas, rotas, tabelas, dependências, nomes de variáveis de ambiente (nunca os valores) e pull requests.
- **Uma pasta** com PRD, anotações, wireframes e planilhas. Ele separa por tipo antes de ler.
- **Transcrições de reunião** em `.vtt`, `.srt`, `.txt`, `.docx` ou o JSON que o seu gravador exporta (Zoom, Meet, Teams, Granola, Otter, Fireflies). Os passos do cliente saem do que as pessoas disseram, e cada afirmação leva a citação exata — conferida pela ferramenta contra a transcrição.
- **O seu gerenciador de tarefas**: Jira, ClickUp, Linear, Asana, Trello, Notion, monday ou GitHub Issues, pela exportação ou por um conector que o seu agente já tenha.

Quando você junta o repositório com o gerenciador, aparece o que mais interessa. O ticket diz "Concluído". O código não tem nada. O mapa marca aquela peça com um vazamento e já abre a correção. Você descobre por uma figura, e não por um cliente reclamando.

![Uma ficha do mapa: o ticket CRUMB-11 do Jira diz Concluído, mas nada no código manda SMS](docs/assets/card.png)

## Instale

**O jeito mais fácil**: cole isto no seu agente e deixe ele fazer o resto.

```text
Instale o journey-mapper para mim lendo https://raw.githubusercontent.com/haroldsneto07/journey-mapper/main/llms.txt
```

**Claude Code**, como plugin:

```
/plugin marketplace add haroldsneto07/journey-mapper
/plugin install journey-mapper@journey-mapper
```

**Claude Code ou Codex**, copiando a pasta:

```bash
git clone https://github.com/haroldsneto07/journey-mapper
cp -r journey-mapper/skills/journey-mapper ~/.claude/skills/    # Claude Code
cp -r journey-mapper/skills/journey-mapper ~/.codex/skills/     # Codex
```

**Claude na web ou no app**: baixe o `journey-mapper.zip` em [Releases](https://github.com/haroldsneto07/journey-mapper/releases) e envie onde o Claude lista as suas skills (Configurações → Capacidades).

Precisa de Python 3.9 ou mais novo, só a biblioteca padrão, e do git para repositórios.

## Use

É só pedir do seu jeito. Ele responde na língua em que você escreve, e a página tem botão para trocar entre português e inglês.

- "Mapeia o ./meu-app. Eu não leio código — quero ver o que está pronto e o que ainda está em andamento."
- "Mapeia github.com/acme/loja e usa esta exportação do Jira para o status. O Jira está falando a verdade?"
- "Esta é a transcrição da reunião de kickoff de ontem. Nada foi construído. Desenha o mapa para a dona aprovar os passos antes."
- "Só temos esta pasta e uma exportação do ClickUp. Onde a gente está?"
- "Mesclamos três PRs esta semana. Atualiza o mapa."

O agente lê tudo, escreve `docs/journey-map/journey-map.json`, confere contra cerca de cinquenta regras e gera `docs/journey-map/index.html`. Você abre a página.

Quando o produto tem telas que dá para abrir, o mapa ganha também a visão **Telas**: cada tela com a foto e os botões, campos e menus dela, contados no código e vistos num navegador. E, se alguém que revisa o design der nota às telas contra as regras dele, a visão **Avaliação** mostra cada nota com o fato por trás. O mapa mostra; nunca dá nota. Precisa mandar no WhatsApp ou num slide? Ele exporta o mapa inteiro, uma ficha só ou a versão de celular em PNG, e o mapa em PDF.

## Mantenha vivo

Mapa que ninguém atualiza mente em uma semana. Por isso ele mora no repositório, ao lado do código que descreve, e cada mudança atualiza o mapa no mesmo pull request. Um passo no seu CI faz o build falhar quando uma ficha fica para trás do código:

```bash
python3 skills/journey-mapper/scripts/journey_map.py vendor   # uma vez: copia o verificador para .journey-map/
python3 -I -B .journey-map/journey_map.py check --stale        # no CI
```

## De onde vêm as regras

O blueprint de serviço é de Lynn Shostack (1984) e do time de Mary Jo Bitner (2008). "Nada está pronto sem prova" e manter uma explicação interativa do núcleo do produto no repositório vêm de Simon Willison. "Nenhum código antes de o dono aprovar o desenho" é de Jesse Vincent, do Superpowers. Entrevista antes de construir, fatias verticais e portas de mão única vêm de Matt Pocock. A conferência mais barata primeiro, código antes de um juiz de IA, vem de Hamel Husain e Shreya Shankar. A lista completa, com links, está em [`references/sources.md`](skills/journey-mapper/references/sources.md), e a pesquisa por trás — em português — fica em `references/library/`.

## Licença

MIT. Use, adapte, coloque no setup de agentes da sua empresa. A exceção é o filme: a voz é minha, e a música e um dos efeitos sonoros são de outras pessoas. Os créditos estão na [página dele](https://haroldsneto07.github.io/journey-mapper/film.html).

---

Se o seu quadro de tarefas, o seu repositório e a sua última reunião estivessem desenhados na mesma página amanhã, qual caixa você encontraria vazia?
