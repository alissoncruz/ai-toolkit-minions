# Plano: toolkit genérico para qualquer projeto

Data: 2026-12-03
Repositório: toolkit
Status: proposto

## Objetivo

O ai-toolkit-minions deixa de ser o contexto Cursor só do Atende e passa a ser um toolkit genérico, sincronizável em qualquer projeto de software, com cinco skills (planejar, codificar, testar, revisar, abrir pull request) e packs opcionais de stack.

## Fora de escopo

Este arquivo não implementa a mudança. O código só começa noutro chat, depois que a pessoa gravar `Status: aceito`.

Não edita o repositório `atende-ai-assistente`. Não cria pack de Node, Python, frontend nem de outra stack. Não implementa o plano `plans/2026-11-27-skill-api-swagger.md` e não apaga os planos já gravados. Não publica plugin nem marketplace do Cursor. Não muda a lista de modelos caros do gancho. Não faz o gancho rodar teste, formatador ou linter. Não copia `features.log`, `plans/` nem `AGENTS.md` para o projeto de destino. O agente não troca este status para `aceito`.

## Módulos

Muda o núcleo deste repositório: regras sempre ligadas, as cinco skills, o gancho de custo (só o texto da mensagem), `scripts/sync-into-project.sh`, `scripts/check-sync.sh`, `README.md`, `AGENTS.md`, `knowledge/INDEX.md` e `templates/AGENTS.project.md`.

Entra o pack `packs/java-hexagonal/`, com o que hoje é específico do monólito Atende. Entra `scripts/test-sync.sh`.

O produto Atende só é chamado depois, por quem rodar o sync com o pack. Este trabalho não roda esse comando no produto.

## Critério

Convenção atual do Cursor, usada na estrutura abaixo.

- Regra de projeto é `.cursor/rules/*.mdc` com `description`, `globs` e `alwaysApply`. Com `alwaysApply: true`, glob e description não filtram: a regra entra em todo chat. Regra sempre ligada fica curta e só carrega invariante.
- Procedimento entra em skill, em `.cursor/skills/<nome>/SKILL.md`. `name` é igual à pasta. `description` diz quando usar e quando não usar: é isso que faz o agente puxar a skill. `paths` limita por arquivo; as cinco skills do núcleo ficam sem `paths`, porque valem em qualquer projeto. `disable-model-invocation` fica desligado, para o agente aplicar a skill quando a descrição casar, e a pessoa também poder chamar com `/`.
- A skill de revisão se chama `code-review` para não disputar o nome com a skill embutida `/review`.
- Gancho fica em `.cursor/hooks.json` (version 1). O script lê JSON no stdin e devolve JSON no stdout. O gancho atual, `preToolUse` no `Task` e `subagentStart`, continua válido.
- Detalhe de linguagem ou arquitetura não fica no núcleo. Fica num pack, aplicado só no projeto que o pedir.

## Estrutura proposta

```text
ai-toolkit-minions/
  AGENTS.md
  README.md
  features.log
  knowledge/INDEX.md
  plans/
  templates/
    PLAN.md
    AGENTS.project.md
  scripts/
    sync-into-project.sh
    check-sync.sh
    test-model-cost-guard.py
    test-sync.sh
  packs/
    java-hexagonal/
      README.md
      rules/
        architecture.mdc
        java-hexagonal.mdc
        maven.mdc
      skills/
        add-module/SKILL.md
        add-use-case/SKILL.md
      templates/
        AGENTS.project.md
  .cursor/
    hooks.json
    hooks/model-cost-guard.py
    rules/
      engineering.mdc
      plan-before-feature.mdc
      token-economy.mdc
    skills/
      plan-feature/SKILL.md
      code/SKILL.md
      test/SKILL.md
      code-review/SKILL.md
      pull-request/SKILL.md
```

O pack mora fora de `.cursor/`. Abrir este repositório no Cursor não carrega Java nem Maven. O núcleo, sim.

## As cinco skills

Cada skill tem o corpo em português. A `description` é o gatilho.

| Skill | Gatilho | O que faz |
| --- | --- | --- |
| `plan-feature` | Feature ou mudança de comportamento nova. Também quando um plano em `plans/` ainda está `proposto` e a pessoa pede para implementar. Não dispara em typo, rename, um arquivo, formatação ou texto curto. | Confirma o repositório. Lê o `knowledge/INDEX.md` do projeto, se existir, e abre só o arquivo da tarefa. Grava `plans/AAAA-MM-DD-slug.md` na forma de `templates/PLAN.md` do projeto ou, se o projeto não tiver, de `.cursor/templates/PLAN.md`. Preenche objetivo, fora de escopo, módulos, passos, como provar, riscos e a frase da seção Log. Deixa `Status: proposto` e para. Não cria `features.log`. |
| `code` | Implementar código de um plano com `Status: aceito`, ou tarefa de código que a regra de plano trata como simples. Não dispara se o plano da feature ainda está `proposto` (aí vale `plan-feature`). Não dispara quando o pedido é só revisar ou só abrir PR. | Lê `AGENTS.md` e o código em volta antes de editar. Segue o padrão, o nome e o tratamento de erro que o projeto já usa. Faz o menor diff que resolve o pedido. Não refatora de carona, não cria abstração para um único uso e não acrescenta dependência que o plano não pediu. Valida entrada na borda. Não grava segredo, token nem dado pessoal em código, teste ou log. Comentário só para restrição que o código não mostra. Ao mudar comportamento, chama a skill `test` no mesmo trabalho. |
| `test` | Escrever, alterar ou rodar teste, ou fechar uma mudança de comportamento feita pela skill `code`. Não dispara em typo sem comportamento. | Usa o runner e o estilo que o projeto já tem. A ordem de busca do comando é: o que `AGENTS.md` ou o README mandam; o comando de teste do CI, se o workflow estiver no repositório; senão um runner só, o do ecossistema presente (`npm test`, `pytest`, `go test`, `cargo test`, `dotnet test`, `mvn -B -ntp test`). Cobre a mudança, uma borda e o caminho de falha que a mudança toca. Testa comportamento pela interface pública. Não apaga asserção para ficar verde. O teste é determinístico. Se não houver harness, para e diz isso; não instala framework novo. Roda o comando focado e relata o resultado. Em mudança visível para a pessoa, percorre o fluxo e diz o que não conseguiu verificar. |
| `code-review` | A pessoa pede revisão, code review, ou para olhar um diff ou PR. Também cabe antes de abrir PR, se a pessoa pediu revisão. Não dispara para implementar a correção. | Lê o diff e o intento. Relata achados primeiro, por gravidade: defeito, risco, nit. Confere correção, teste faltando, segurança (autorização, injeção, segredo), erro, compatibilidade de API e escopo. Não pede nit que um formatador já cobre. Não reescreve o código. Se não houver achado, diz isso e o risco que ainda resta. |
| `pull-request` | A pessoa pede para abrir, atualizar ou descrever um pull request. Não dispara para implementar. | Um assunto por PR quando der para separar. Título no imperativo, dizendo o que muda para quem lê. Corpo com: por que, o que muda, como testar, riscos, e o plano em `plans/` se houver. Se o repositório tiver template de PR, preenche as seções dele. Escreve no idioma do repositório; se o repositório não mostrar um idioma, usa o idioma do pedido. Não afirma teste que não rodou. Se `code-review` já rodou neste trabalho, copia os achados para Riscos, sem revisar de novo. Não faz merge. |

## O que já existe

| Peça | Destino |
| --- | --- |
| `.cursor/rules/plan-before-feature.mdc` | Fica no núcleo. O texto deixa de citar caso de uso, módulo e POM como definição do fluxo. Feature ou mudança de comportamento continua passando pela skill `plan-feature`, com `Status: aceito` escrito pela pessoa. Tarefa simples continua sem plano e sem linha no log. Na entrega, a linha vai para o `features.log` do repositório que mudou; o arquivo é criado nesse momento se ainda não existir. |
| `.cursor/rules/token-economy.mdc` | Fica no núcleo. Tarefa simples passa a ser typo, rename, um arquivo, formatação, texto curto ou ajuste isolado sem comportamento novo. A linha `complexidade: alta` passa a valer para mudança que cruza fronteira do sistema ou bug sem causa óbvia. `modelo-pedido` continua igual. O gancho e o índice continuam citados. |
| `.cursor/rules/architecture.mdc` | Sai do núcleo. Entra no pack, ainda com `alwaysApply: true`, porque quem pede o pack aceita o monólito modular como invariante daquele projeto. O texto deixa de apontar para o índice deste toolkit. Os ADRs ficam no próprio produto (`docs/adr/`, `MODULES.md`, `ARCHITECTURE.md`), um arquivo só quando a tarefa mudar fronteira ou stack. |
| `.cursor/rules/java-hexagonal.mdc` | Entra no pack, com o glob `**/*.java`, sem mudança de regra. |
| `.cursor/rules/maven.mdc` | Entra no pack, com o glob `**/pom.xml`, sem mudança de regra. |
| `.cursor/rules/engineering.mdc` | Nova, no núcleo, `alwaysApply: true`, curta. Aponta as cinco skills, manda o menor diff, manda verificar antes de dizer que acabou, e manda ler o `AGENTS.md` do projeto e, se existir, o `knowledge/INDEX.md` do projeto. Não cita Atende, Java nem Maven. |
| `.cursor/skills/plan-feature` | Fica no núcleo, com o comportamento da tabela acima. O id `plan-feature` permanece, porque a regra e os planos já citam esse nome. |
| `.cursor/skills/add-module` | Entra no pack, com os `paths` de POM que já tem. |
| `.cursor/skills/add-use-case` | Entra no pack, com os `paths` Java que já tem. |
| `.cursor/skills/code`, `test`, `code-review`, `pull-request` | Novas, no núcleo, como na tabela. |
| `.cursor/hooks/model-cost-guard.py`, `hooks.json`, `scripts/test-model-cost-guard.py` | Ficam no núcleo e entram em todo sync. A lógica permanece: sem a linha `complexidade: alta` ou `modelo-pedido`, `preToolUse` troca o modelo caro por `composer-2.5` e `subagentStart` recusa. A mensagem que hoje diz "fronteira entre módulos" passa a dizer "mudança que cruza fronteira do sistema ou bug sem causa óbvia". A lista de modelos não muda. |
| `knowledge/INDEX.md` | Passa a listar só documentos deste toolkit (planos, log, skills, pack). O mapa dos ADRs do Atende sai do contexto do agente e fica no `README.md` do pack, para quem mantém o pack. |
| `templates/PLAN.md` | Fica. O sync também grava uma cópia em `.cursor/templates/PLAN.md` do destino, sem sobrescrever `templates/PLAN.md` se o projeto já tiver o seu. |
| `templates/AGENTS.project.md` | Vira o modelo genérico (cinco skills, plano, economia de tokens, sem arquitetura Java). O texto Atende atual vai para `packs/java-hexagonal/templates/AGENTS.project.md`. O sync não sobrescreve o `AGENTS.md` do destino. |
| `AGENTS.md` e `README.md` deste repositório | Passam a descrever o toolkit genérico, as cinco skills, o gancho e o sync com pack. Este repositório deixa de se apresentar como monólito Java. |
| `features.log` | Fica na raiz. O sync não copia. Cada projeto guarda o próprio log. |
| `plans/2026-11-27-log-feature.md` | Fica como está, `aceito`. |
| `plans/2026-11-27-skill-api-swagger.md` | Fica como está, `proposto`. Se um dia for aceito, a skill nasce no pack Java ou num pack de API, num plano seguinte. |
| `scripts/sync-into-project.sh` e `scripts/check-sync.sh` | Generalizam, como na seção abaixo. |

Nada é apagado sem outro lugar. O que sai do núcleo é o pressuposto de que todo projeto é o monólito Java do Atende.

## Packs e sync

Um pack é uma pasta em `packs/<nome>/` com `rules/`, `skills/` e, se precisar, `templates/` e `README.md`. O README do pack não entra no sync. Este trabalho cria um pack só: `java-hexagonal`.

O script `scripts/sync-into-project.sh <raiz> [--pack <nome>]... [--core-only]` funciona assim.

1. A raiz de destino não pode ser este repositório. `--pack` e `--core-only` juntos são erro. Pack com nome inexistente é erro e não escreve nada.
2. Sem flags, se o destino já tem `.cursor/minions.json`, o script reaplica os packs gravados nesse arquivo. Sem flags e sem manifesto, copia só o núcleo.
3. `--pack` repetível substitui a lista e grava o manifesto. `--core-only` grava a lista vazia.
4. O núcleo copiado é `.cursor/rules`, `.cursor/skills`, `.cursor/hooks`, `.cursor/hooks.json` e `.cursor/templates/PLAN.md`. Cada pack acrescenta as suas rules e skills ao lado do núcleo, e os templates em `.cursor/templates/<pack>/`.
5. Nome de arquivo repetido entre núcleo e pack, ou entre dois packs, faz o script parar antes de escrever.
6. O manifesto `.cursor/minions.json` guarda `packs` e `files` (caminhos relativos a `.cursor/` que o sync escreveu). Na execução seguinte, o script apaga no destino só caminhos que o manifesto anterior listava e que a seleção nova não tem. Arquivo que o projeto criou e que não está no manifesto permanece.
7. Destino sem manifesto que ainda tem `rules/java-hexagonal.mdc` (cópia antiga deste toolkit) faz o script parar, sem apagar, e pedir `--pack java-hexagonal` ou `--core-only`. Assim um sync rotineiro no Atende não perde a arquitetura por falta de flag.
8. Se `hooks.json` do destino existe, difere do núcleo e não está no manifesto, o script para sem sobrescrever.
9. O script mantém o bit de execução de `model-cost-guard.py`.

`scripts/check-sync.sh <raiz>` lê o manifesto, recalcula a lista a partir do núcleo e dos packs citados, e falha se a lista ou o conteúdo divergir. Arquivo do destino que o manifesto não cita é ignorado.

Comando do Atende, depois deste trabalho, documentado no README:

```bash
scripts/sync-into-project.sh /caminho/do/atende-ai-assistente --pack java-hexagonal
```

Um projeto sem pack usa o mesmo script só com a raiz. O gancho de custo vai junto nos dois casos. O README lembra que o workspace precisa estar confiável para o gancho rodar, e que um chat antigo não carrega regra nova.

## Passos

1. Criar `packs/java-hexagonal/` e mover para lá `architecture.mdc`, `java-hexagonal.mdc`, `maven.mdc`, `add-module`, `add-use-case` e o `AGENTS.project.md` atual. Ajustar o texto de `architecture.mdc` para apontar os ADRs do próprio produto. Gravar o mapa antigo de documentos no README do pack.
2. Acrescentar `engineering.mdc`. Generalizar o texto de `plan-before-feature.mdc`, `token-economy.mdc` e da skill `plan-feature`.
3. Criar as skills `code`, `test`, `code-review` e `pull-request` com a `description` e o corpo definidos neste plano.
4. Trocar a frase do gancho que ainda cita fronteira entre módulos. Rodar `scripts/test-model-cost-guard.py` e manter os casos que já passam.
5. Reescrever `sync-into-project.sh` e `check-sync.sh` com manifesto, `--pack` e `--core-only`. Gravar `scripts/test-sync.sh`.
6. Generalizar `templates/AGENTS.project.md`, `AGENTS.md`, `README.md` e `knowledge/INDEX.md`.
7. Provar com os comandos da seção seguinte. Não rodar o sync dentro de `atende-ai-assistente`.

## Como provar

`scripts/test-model-cost-guard.py` termina com `model-cost-guard: ok`.

`scripts/test-sync.sh` cria diretórios temporários e mostra quatro resultados: sync sem pack não contém `java-hexagonal`, `maven` nem `add-module`; sync com `--pack java-hexagonal` contém esses arquivos e o núcleo; um arquivo estranho em `.cursor/rules/` sobrevive aos dois syncs; destino sem manifesto que já tem `java-hexagonal.mdc` faz o script sair com erro até receber `--pack java-hexagonal` ou `--core-only`. No fim, `check-sync.sh` passa no destino gerado e falha se um arquivo sincronizado for alterado.

Busca no núcleo (`.cursor/` e `templates/AGENTS.project.md`) não acha `atendeai`, `Atende` nem `pom.xml`. Essas palavras ficam só no pack e nos planos antigos.

Um plano com `Status: proposto` deixa `features.log` intocado.

## Riscos

O sync antigo apagava `.cursor/rules`, `skills` e `hooks` do destino. O novo não apaga arquivo fora do manifesto. A trava do `java-hexagonal.mdc` legado existe para o Atende não perder regra num sync sem flag. Projeto que editou o `hooks.json` copiado e ainda não tem manifesto precisa resolver o arquivo à mão antes do primeiro sync novo.

Cinco skills com descrição frouxa entram todas no mesmo chat e gastam contexto. A `description` de cada uma diz o caso em que não dispara. A regra `engineering.mdc` fica curta de propósito: três regras sempre ligadas (engineering, plano, tokens), no lugar das três de hoje (arquitetura, plano, tokens).

Quem sincronizar o núcleo num projeto que já tem as próprias regras soma contexto. O script não apaga essas regras.

A skill `pull-request` descreve o corpo do PR e não escolhe a ferramenta de forge. No Cloud Agent ela segue a ferramenta de PR do ambiente; no desktop, a que o repositório já usa. Se o plano de implementação inventar comando de um forge só, o toolkit deixa de servir qualquer projeto.

O gancho continua a barrar modelo caro em toda tarefa sem marcador, inclusive tarefa difícil. É o comportamento atual. A mensagem deixa de falar em módulo Java.

## Decisões já tomadas

- O portão `Status: aceito` continua obrigatório para feature e mudança de comportamento, em qualquer projeto que receber o sync. Tarefa simples segue sem plano. Se este plano for aceito sem ressalva, a implementação usa essa regra.
- Ids em inglês, corpo em português: `plan-feature`, `code`, `test`, `code-review`, `pull-request`.
- Packs ficam neste repositório. O produto não guarda a fonte das regras.
- O gancho de custo faz parte do núcleo e entra em todo sync.
- Distribuição continua sendo o script de sync, não um plugin.
- Este trabalho, depois de aceito, não roda o sync no `atende-ai-assistente`. O README só documenta o comando.

## Perguntas em aberto

1. O portão `Status: aceito` deve mesmo valer para todo projeto sincronizado? O padrão recomendado é sim, igual hoje, com a mesma isenção de tarefa simples. Se a resposta for não, o núcleo só oferece a skill `plan-feature` quando a pessoa pedir plano, e a regra deixa de bloquear código.
2. Os ids das skills ficam em inglês, como acima? O padrão recomendado é sim, com `code-review` no lugar de `review`. Se a resposta for português, os ids passam a `planejar`, `codificar`, `testar`, `revisar` e `pull-request`, e a skill de plano muda de nome em relação à regra atual.

Sem resposta, a implementação segue o padrão recomendado nas duas.

## Log

toolkit-generico — O toolkit passa a servir qualquer projeto, com cinco skills e packs opcionais de stack.
