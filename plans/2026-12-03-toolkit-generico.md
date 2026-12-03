# Plano: toolkit genérico e multi-linguagem

Data: 2026-12-03
Repositório: toolkit
Status: proposto

## Objetivo

O ai-toolkit-minions deixa de ser o contexto Cursor só do Atende e passa a ser um toolkit genérico, sincronizável em qualquer projeto. O núcleo traz as cinco skills (planejar, codificar, testar, revisar, abrir pull request). A pessoa escolhe as linguagens e as camadas do projeto, e o sync aplica os packs correspondentes por cima do núcleo.

## Fora de escopo

Este arquivo não implementa a mudança. O código só começa noutro chat, depois que a pessoa gravar `Status: aceito`.

Não edita o repositório `atende-ai-assistente`. Não implementa o plano `plans/2026-11-27-skill-api-swagger.md` e não apaga os planos já gravados. Não publica plugin nem marketplace do Cursor. Não muda a lista de modelos caros do gancho. Não faz o gancho rodar teste, formatador ou linter. Não copia `features.log`, `plans/` nem `AGENTS.md` para o projeto de destino. O agente não troca este status para `aceito`.

Não cria, nesta entrega, pack de gradle, spring, react, django, fastapi, nest, rust, dotnet, php, ruby, swift, nem pack de linter isolado. Não cria pack `javascript` separado. Não detecta arquitetura hexagonal nem o pack `atende` a partir de arquivos.

## Módulos

Muda o núcleo deste repositório: regras sempre ligadas, as cinco skills, o gancho de custo (só o texto da mensagem), `scripts/sync-into-project.sh`, `scripts/check-sync.sh`, `README.md`, `AGENTS.md`, `knowledge/INDEX.md` e `templates/AGENTS.project.md`.

Entram os packs listados na seção Packs iniciais e o guia `packs/_template/`. Entra `scripts/test-sync.sh`.

O produto Atende só é chamado depois, por quem rodar o sync com `--pack atende`. Este trabalho não roda esse comando no produto.

## Critério

Convenção atual do Cursor, usada na estrutura abaixo.

- Regra de projeto é `.cursor/rules/*.mdc` com `description`, `globs` e `alwaysApply`. Com `alwaysApply: true`, glob e description não filtram: a regra entra em todo chat. Regra sempre ligada fica curta e só carrega invariante.
- Procedimento entra em skill, em `.cursor/skills/<nome>/SKILL.md`. `name` é igual à pasta. `description` diz quando usar e quando não usar: é isso que faz o agente puxar a skill. `paths` limita por arquivo. As cinco skills do núcleo ficam sem `paths`, porque valem em qualquer projeto. `disable-model-invocation` fica desligado.
- A skill de revisão se chama `code-review` para não disputar o nome com a skill embutida `/review`.
- Gancho fica em `.cursor/hooks.json` (version 1). O script lê JSON no stdin e devolve JSON no stdout. O gancho atual, `preToolUse` no `Task` e `subagentStart`, continua válido.
- Detalhe de linguagem, build ou arquitetura não fica no núcleo. Fica num pack, aplicado só no projeto que o pedir. Regra de linguagem usa glob e `alwaysApply: false`, para um repositório com duas linguagens não carregar a outra em todo chat. Regra de arquitetura ou de produto pode usar `alwaysApply: true`, e fica com menos de 40 linhas.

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
    _template/
      README.md
      pack.json.example
      rules/language.mdc.example
    java/
      pack.json
      rules/java.mdc
    kotlin/
      pack.json
      rules/kotlin.mdc
    python/
      pack.json
      rules/python.mdc
    typescript/
      pack.json
      rules/typescript.mdc
    go/
      pack.json
      rules/go.mdc
    maven/
      pack.json
      rules/maven.mdc
    java-hexagonal/
      pack.json
      rules/architecture.mdc
    atende/
      pack.json
      README.md
      rules/atende.mdc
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

Os packs moram fora de `.cursor/`. Abrir este repositório no Cursor não carrega linguagem nenhuma. O núcleo, sim.

## As cinco skills

Cada skill tem o corpo em português. A `description` é o gatilho. Nenhuma delas cita comando de uma linguagem. O comando sai da seção Como as skills leem o pack.

| Skill | Gatilho | O que faz |
| --- | --- | --- |
| `plan-feature` | Feature ou mudança de comportamento nova. Também quando um plano em `plans/` ainda está `proposto` e a pessoa pede para implementar. Não dispara em typo, rename, um arquivo, formatação ou texto curto. | Confirma o repositório. Lê o `knowledge/INDEX.md` do projeto, se existir, e abre só o arquivo da tarefa. Se existir `.cursor/minions.json`, cita os packs já escolhidos na seção Módulos do plano. Grava `plans/AAAA-MM-DD-slug.md` na forma de `templates/PLAN.md` do projeto ou, se o projeto não tiver, de `.cursor/templates/PLAN.md`. Deixa `Status: proposto` e para. Não cria `features.log`. |
| `code` | Implementar código de um plano com `Status: aceito`, ou tarefa de código que a regra de plano trata como simples. Não dispara se o plano da feature ainda está `proposto`. Não dispara quando o pedido é só revisar ou só abrir PR. | Lê `AGENTS.md` e o código em volta antes de editar. Segue o padrão, o nome e o tratamento de erro que o projeto já usa. As regras de linguagem entram pelo glob do Cursor, não por texto copiado na skill. Faz o menor diff que resolve o pedido. Não refatora de carona, não cria abstração para um único uso e não acrescenta dependência que o plano não pediu. Valida entrada na borda. Não grava segredo, token nem dado pessoal em código, teste ou log. Comentário só para restrição que o código não mostra. Se houver comando `build` ou `lint` resolvido, roda o que a mudança pode quebrar e relata o que não rodou. Ao mudar comportamento, chama a skill `test` no mesmo trabalho. |
| `test` | Escrever, alterar ou rodar teste, ou fechar uma mudança de comportamento feita pela skill `code`. Não dispara em typo sem comportamento. | Usa o comando `test` resolvido. Cobre a mudança, uma borda e o caminho de falha que a mudança toca. Testa comportamento pela interface pública, no estilo do teste vizinho. Não apaga asserção para ficar verde. O teste é determinístico. Se não houver comando, para e diz isso; não instala framework novo. Roda o comando focado e relata o resultado. Em mudança visível para a pessoa, percorre o fluxo e diz o que não conseguiu verificar. |
| `code-review` | A pessoa pede revisão, code review, ou para olhar um diff ou PR. Também cabe antes de abrir PR, se a pessoa pediu revisão. Não dispara para implementar a correção. | Lê o diff e o intento. Relata achados primeiro, por gravidade: defeito, risco, nit. Confere correção, teste faltando, segurança (autorização, injeção, segredo), erro, compatibilidade de API e escopo. Se a mudança pedia o comando `test` ou `lint` resolvido e o trabalho não relata esse comando, isso entra como risco. Não pede nit que um formatador já cobre. Não reescreve o código. Se não houver achado, diz isso e o risco que ainda resta. |
| `pull-request` | A pessoa pede para abrir, atualizar ou descrever um pull request. Não dispara para implementar. | Um assunto por PR quando der para separar. Título no imperativo, dizendo o que muda para quem lê. Corpo com: por que, o que muda, como testar, riscos, e o plano em `plans/` se houver. "Como testar" usa o comando que o projeto documenta ou, na falta dele, o comando `test` resolvido. Se o repositório tiver template de PR, preenche as seções dele. Escreve no idioma do repositório; se o repositório não mostrar um idioma, usa o idioma do pedido. Não afirma teste que não rodou. Se `code-review` já rodou neste trabalho, copia os achados para Riscos, sem revisar de novo. Não faz merge. |

## Como as skills leem o pack

`code`, `test` e `pull-request` resolvem `test`, `lint` e `build` nesta ordem.

1. O comando que `AGENTS.md` ou o README do projeto nomeia para esse fim.
2. Os `commands` dos packs aplicados. A lista está em `.cursor/minions.json`, no campo `packs`. Cada comando está em `.cursor/packs/<nome>/pack.json`. Pack com `kind: layer` ganha de pack com `kind: language` na mesma chave. `null` não conta. Duas layers com a mesma chave preenchida: a skill para e mostra as duas.
3. Para a chave `test` apenas, o comando de teste do CI, se o workflow estiver no repositório.
4. Se nada declarar, a skill diz que não há comando. Não inventa comando pela extensão do arquivo.

O pack `typescript` grava `npm` no `pack.json`. A regra desse pack manda trocar `npm` por `pnpm` ou `yarn` quando o lockfile for desse gerenciador. A skill aplica essa troca ao ler o comando desse pack. Um gerenciador só. Não há outro placeholder.

Acrescentar uma linguagem nova não edita essas skills. O pack novo traz `pack.json` e regras; as skills já leem qualquer pack aplicado.

## O que já existe

| Peça | Destino |
| --- | --- |
| `.cursor/rules/plan-before-feature.mdc` | Fica no núcleo. O texto deixa de citar caso de uso, módulo e POM como definição do fluxo. Feature ou mudança de comportamento continua passando pela skill `plan-feature`, com `Status: aceito` escrito pela pessoa. Tarefa simples continua sem plano e sem linha no log. Na entrega, a linha vai para o `features.log` do repositório que mudou; o arquivo é criado nesse momento se ainda não existir. |
| `.cursor/rules/token-economy.mdc` | Fica no núcleo. Tarefa simples passa a ser typo, rename, um arquivo, formatação, texto curto ou ajuste isolado sem comportamento novo. A linha `complexidade: alta` passa a valer para mudança que cruza fronteira do sistema ou bug sem causa óbvia. `modelo-pedido` continua igual. |
| `.cursor/rules/architecture.mdc` | Sai do núcleo. Vira `packs/java-hexagonal/rules/architecture.mdc`, genérica: pastas `domain`, `application`, `adapters`, pacote raiz do próprio projeto, domínio sem framework, porta síncrona, evento para fato já ocorrido, teste de domínio sem subir o framework. `alwaysApply: true`. Sem `com.atendeai` e sem apontar para o índice deste toolkit. |
| `.cursor/rules/java-hexagonal.mdc` | O layout hexagonal vai para o pack `java-hexagonal`. O prefixo `com.atendeai.<módulo>` vai para o pack `atende`. A regra de linguagem nova, `packs/java/rules/java.mdc`, cobre o glob `**/*.java` com prática de linguagem, sem arquitetura. |
| `.cursor/rules/maven.mdc` | O hábito genérico de POM (módulo no pai, `relativePath` para o pai que já existe, versão gerida no parent) vai para `packs/maven/`. A coordenada `com.atendeai:atendeai:0.1.0-SNAPSHOT` e os caminhos `modules/*` e `apps/api` vão para o pack `atende`. |
| `.cursor/rules/engineering.mdc` | Nova, no núcleo, `alwaysApply: true`, curta. Aponta as cinco skills, manda o menor diff, manda verificar antes de dizer que acabou, e manda ler o `AGENTS.md` do projeto e, se existir, o `knowledge/INDEX.md` do projeto. Não cita linguagem. |
| `.cursor/skills/plan-feature` | Fica no núcleo, com o comportamento da tabela. O id `plan-feature` permanece. |
| `.cursor/skills/add-module` e `add-use-case` | Entram no pack `atende`, com os `paths` que já têm. |
| `.cursor/skills/code`, `test`, `code-review`, `pull-request` | Novas, no núcleo. |
| `.cursor/hooks/model-cost-guard.py`, `hooks.json`, `scripts/test-model-cost-guard.py` | Ficam no núcleo e entram em todo sync. A lógica permanece. A mensagem que hoje diz "fronteira entre módulos" passa a dizer "mudança que cruza fronteira do sistema ou bug sem causa óbvia". A lista de modelos não muda. |
| `knowledge/INDEX.md` | Passa a listar os documentos deste toolkit e o guia de pack. O mapa dos ADRs do Atende fica no README do pack `atende`. |
| `templates/PLAN.md` | Fica. O sync grava uma cópia em `.cursor/templates/PLAN.md` do destino, sem sobrescrever `templates/PLAN.md` se o projeto já tiver o seu. |
| `templates/AGENTS.project.md` | Vira o modelo genérico (cinco skills, plano, economia de tokens, escolha de packs). O texto Atende atual vai para `packs/atende/templates/AGENTS.project.md`. O sync não sobrescreve o `AGENTS.md` do destino. |
| `AGENTS.md` e `README.md` deste repositório | Passam a descrever o núcleo, as cinco skills, a escolha de packs e o gancho. |
| `features.log` | Fica na raiz. O sync não copia. Cada projeto guarda o próprio log. |
| `plans/2026-11-27-log-feature.md` | Fica como está, `aceito`. |
| `plans/2026-11-27-skill-api-swagger.md` | Fica como está, `proposto`. Se um dia for aceito, nasce num pack de API, num plano seguinte. |
| `scripts/sync-into-project.sh` e `scripts/check-sync.sh` | Passam a aceitar vários packs, como na seção Como a pessoa escolhe. |

Nada é apagado sem outro lugar. O que sai do núcleo é o pressuposto de que todo projeto é o monólito Java do Atende.

## Packs iniciais

Cada pack tem `pack.json` com `name`, `kind` (`language` ou `layer`), `requires` e `commands` (`test`, `lint`, `build`; `null` quando o pack não define). A regra fica em `rules/*.mdc`. Skill extra só quando o fluxo é daquele stack. O README do pack não entra no sync. O sync grava `pack.json` em `.cursor/packs/<nome>/pack.json` do destino.

| Pack | Tipo | Exige | test | lint | build |
| --- | --- | --- | --- | --- | --- |
| `java` | language | — | null | null | null |
| `kotlin` | language | — | null | null | null |
| `python` | language | — | `pytest` | null | null |
| `typescript` | language | — | `npm test` | `npm run lint` | `npm run build` |
| `go` | language | — | `go test ./...` | `go vet ./...` | `go build ./...` |
| `maven` | layer | — | `mvn -B -ntp test` | null | `mvn -B -ntp -DskipTests package` |
| `java-hexagonal` | layer | `java` | null | null | null |
| `atende` | layer | `java`, `maven`, `java-hexagonal` | null | null | null |

`typescript` cobre `.ts`, `.tsx`, `.js`, `.jsx`, `.mjs` e `.cjs`. Projeto só JavaScript usa esse pack. `java` e `kotlin` não trazem comando de build: quem escolhe `maven` fornece `mvn`. Sem pack de build e sem comando no README ou no CI, a skill diz que não há comando.

Prática de cada regra, curta.

- `java`, glob `**/*.java`: versão de Java que o build já usa; não engolir exceção; try-with-resources; teste de lógica pura sem container; não acrescentar framework por causa da regra.
- `kotlin`, globs `**/*.kt` e `**/*.kts`: não usar `!!` para calar o compilador; não abrir coleção mutável na API se o projeto já evita; corrotina só se o projeto já usa.
- `python`, glob `**/*.py`: sem `except` nu; hint em função pública se o projeto já anota; dependência no arquivo que o projeto já usa.
- `typescript`, globs acima: um gerenciador, o do lockfile; não afrouxar `strict`; não usar `any` para calar erro se o projeto já proíbe; seguir o sistema de módulo já usado.
- `go`, glob `**/*.go`: formatação é gofmt; erro relevante não vai para `_`; `context.Context` na posição que o código vizinho já usa.
- `maven`, glob `**/pom.xml`: módulo novo no `<modules>` do pai; `relativePath` para o pai que já existe; versão gerida no parent quando já estiver gerida. Sem groupId de produto.
- `java-hexagonal`: o texto genérico da tabela de destino, `alwaysApply: true`.
- `atende`, `alwaysApply: true`: parent `com.atendeai:atendeai:0.1.0-SNAPSHOT`, pacote `com.atendeai.<módulo>`, pasta `modules/*` ou `apps/api`. Skills `add-module` e `add-use-case` como hoje. README com o mapa dos documentos do produto.

## Como a pessoa escolhe

A escolha fica em `.cursor/minions.json` do projeto, no campo `requested`. O script também grava `packs` (pedido já com os `requires`) e `files` (caminhos que o sync escreveu, relativos a `.cursor/`). A pessoa pode editar `requested` à mão. Não edita `files`.

```bash
scripts/sync-into-project.sh <raiz> [--pack <nome>]... [--core-only] [--detect] [--apply]
```

1. A raiz de destino não pode ser este repositório. `--pack` junto de `--core-only` é erro. `--apply` sem `--detect` é erro. Nome inexistente, pasta sem `pack.json`, ou o nome `_template`, é erro e não escreve nada.
2. `--pack` repetível substitui `requested`. O script acrescenta os `requires`, em ordem estável, e grava a lista resolvida em `packs`. `--pack atende` sozinho aplica `java`, `maven`, `java-hexagonal` e `atende`. O script imprime o pedido e a lista aplicada.
3. `--core-only` grava `requested` vazio e apaga os arquivos de pack que o manifesto anterior listava.
4. Sem flags, com manifesto, o script lê `requested` e resolve de novo. Assim um `requires` novo entra no sync seguinte.
5. Sem flags e sem manifesto, copia só o núcleo e imprime a sugestão de detecção, sem gravá-la.
6. `--detect` imprime a sugestão e termina sem escrever. `--detect --apply` grava essa sugestão em `requested` e sincroniza. Detecção não sugere `java-hexagonal` nem `atende`.
7. O núcleo copiado é `.cursor/rules`, `.cursor/skills`, `.cursor/hooks`, `.cursor/hooks.json` e `.cursor/templates/PLAN.md`. Cada pack acrescenta rules e skills ao lado do núcleo, `pack.json` em `.cursor/packs/<nome>/`, e templates em `.cursor/templates/<pack>/`.
8. Nome de arquivo repetido entre núcleo e pack, ou entre dois packs, faz o script parar antes de escrever. `requires` que não existe também.
9. Na execução seguinte, o script apaga no destino só caminhos que o manifesto anterior listava e que a seleção nova não tem. Arquivo que o projeto criou e que não está no manifesto permanece.
10. Destino sem manifesto que ainda tem `rules/java-hexagonal.mdc` (cópia antiga deste toolkit) faz o script parar, sem apagar, e pedir `--pack atende` ou `--core-only`.
11. Se `hooks.json` do destino existe, difere do núcleo e não está no manifesto, o script para sem sobrescrever.
12. O script mantém o bit de execução de `model-cost-guard.py`.

Sugestão de detecção, só por arquivo marcador, união se houver mais de um.

| Marcador no destino | Sugestão |
| --- | --- |
| `pom.xml` e algum `.java`, sem `.kt` nem `.kts` | `java`, `maven` |
| `pom.xml` e algum `.kt` ou `.kts` | `kotlin`, `maven`; também `java` se houver `.java` |
| `go.mod` | `go` |
| `pyproject.toml`, `requirements.txt` ou `setup.py` | `python` |
| `tsconfig.json`, ou `package.json` | `typescript` |
| `build.gradle` ou `build.gradle.kts` | nenhum pack de build; o script avisa que gradle ainda não tem pack e, se houver fonte, sugere só a linguagem |

`scripts/check-sync.sh <raiz>` lê `requested`, recalcula `packs` e `files`, e falha se a lista ou o conteúdo divergir. Arquivo do destino que o manifesto não cita é ignorado.

Exemplos que o README mostra.

```bash
scripts/sync-into-project.sh /caminho/do/projeto
scripts/sync-into-project.sh /caminho/do/projeto --pack python
scripts/sync-into-project.sh /caminho/do/projeto --pack java --pack maven
scripts/sync-into-project.sh /caminho/do/projeto --detect
scripts/sync-into-project.sh /caminho/do/atende-ai-assistente --pack atende
```

O gancho de custo vai em todo sync. O README lembra que o workspace precisa estar confiável para o gancho rodar, e que um chat antigo não carrega regra nova.

## Como acrescentar uma linguagem

O guia mora em `packs/_template/README.md` e não é um pack. Os passos do guia:

1. Copiar `packs/_template/` para `packs/<id>/`, com id em minúsculas e hífen.
2. Preencher `pack.json`: `name`, `kind`, `requires`, `commands`.
3. Escrever uma regra `.mdc`. Linguagem usa `alwaysApply: false` e globs. Layer de arquitetura pode usar `alwaysApply: true` e fica com menos de 40 linhas.
4. Skill extra só para fluxo exclusivo daquele stack. A `description` diz quando não usar.
5. Não editar as cinco skills do núcleo para citar a linguagem nova.
6. Provar no `scripts/test-sync.sh`: `--pack <id>` copia a regra e o `pack.json`; `requires` faltando faz o script sair com erro; nome de arquivo repetido também.

## Passos

1. Gravar o contrato de `pack.json` e o guia `packs/_template/`. O sync descobre pack por pasta com `pack.json` e ignora `_template`.
2. Repartir as regras e skills atuais em `java`, `maven`, `java-hexagonal` e `atende`, como na tabela de destino. O mapa dos documentos do Atende vai para o README de `atende`.
3. Gravar os packs `kotlin`, `python`, `typescript` e `go` com a regra e os comandos deste plano.
4. Acrescentar `engineering.mdc`. Generalizar `plan-before-feature.mdc`, `token-economy.mdc` e `plan-feature`. Criar `code`, `test`, `code-review` e `pull-request` lendo pack na ordem de comandos.
5. Trocar a frase do gancho que ainda cita fronteira entre módulos. Rodar `scripts/test-model-cost-guard.py`.
6. Reescrever o sync e o check-sync: vários `--pack`, `requires`, manifesto com `requested`, `--detect` e `--detect --apply`, trava do arquivo legado. Gravar `scripts/test-sync.sh`.
7. Generalizar `templates/AGENTS.project.md`, `AGENTS.md`, `README.md` e `knowledge/INDEX.md`, com os exemplos de comando.
8. Provar com a seção seguinte. Não rodar o sync dentro de `atende-ai-assistente`.

## Como provar

`scripts/test-model-cost-guard.py` termina com `model-cost-guard: ok`.

`scripts/test-sync.sh` cria diretórios temporários e mostra estes resultados.

- Sync sem pack não contém `java.mdc`, `maven.mdc`, `add-module` nem `com.atendeai`.
- `--pack java --pack maven` copia essas duas regras e os dois `pack.json`, e não copia `atende`.
- `--pack java-hexagonal` sem `java` sai com erro e não escreve.
- `--pack atende` aplica `java`, `maven`, `java-hexagonal` e `atende`, e o destino contém `com.atendeai`.
- O pack `maven` sincronizado não contém `com.atendeai`.
- `--detect` num fixture com `pom.xml` e um `.java` imprime `java` e `maven` e não cria manifesto.
- `--detect --apply` nesse fixture grava esses dois packs.
- `--detect` não imprime `java-hexagonal` nem `atende`.
- Um arquivo estranho em `.cursor/rules/` sobrevive.
- Destino sem manifesto que já tem `rules/java-hexagonal.mdc` sai com erro até receber `--pack atende` ou `--core-only`.
- `check-sync.sh` passa no destino gerado e falha se um arquivo sincronizado for alterado.

Busca no núcleo (`.cursor/` e `templates/AGENTS.project.md`) não acha `atendeai`, `Atende`, `pom.xml`, `pytest`, `go test` nem `npm test`. O texto das skills `code`, `test` e `pull-request` descreve a ordem de comandos e não cita esses runners.

Um plano com `Status: proposto` deixa `features.log` intocado.

## Riscos

O sync antigo apagava `.cursor/rules`, `skills` e `hooks` do destino. O novo não apaga arquivo fora do manifesto. A trava do `java-hexagonal.mdc` legado existe para o Atende não perder regra num sync sem flag. Projeto que editou o `hooks.json` copiado e ainda não tem manifesto precisa resolver o arquivo à mão antes do primeiro sync novo.

`--pack atende` também aplica `java`, `maven` e `java-hexagonal`. O script imprime a lista. O manifesto guarda `requested` separado de `packs`, para a escolha da pessoa continuar visível.

`--detect --apply` pode sugerir `maven` num repositório que tem `pom.xml` e não é o build que a pessoa quer, ou `typescript` num `package.json` que só guarda ferramenta. Sem `--apply`, a detecção só imprime. Arquitetura e o pack `atende` ficam de fora da sugestão.

Várias linguagens no mesmo projeto carregam várias regras. Regra de linguagem fica no glob, então editar Python não puxa a regra de Go. Várias layers com `alwaysApply: true` somam contexto. Por isso só arquitetura e produto usam esse modo, cada uma com menos de 40 linhas.

Duas layers com o mesmo comando preenchido fazem a skill parar. É melhor do que escolher `mvn` num projeto que também declarou outro runner.

Cinco skills com descrição frouxa entram todas no mesmo chat. A `description` de cada uma diz o caso em que não dispara. A regra `engineering.mdc` fica curta: três regras sempre ligadas no núcleo (engineering, plano, tokens).

Quem sincronizar o núcleo num projeto que já tem as próprias regras soma contexto. O script não apaga essas regras.

A skill `pull-request` descreve o corpo do PR e não escolhe a ferramenta de forge. No Cloud Agent ela segue a ferramenta de PR do ambiente; no desktop, a que o repositório já usa.

O gancho continua a barrar modelo caro em toda tarefa sem marcador, inclusive tarefa difícil. É o comportamento atual. A mensagem deixa de falar em módulo Java.

Um pack fino pode destoar do estilo do projeto. A primeira frase de cada regra de linguagem é seguir o que o projeto já faz. O comando documentado no projeto ganha do `pack.json`.

## Decisões já tomadas

- O portão `Status: aceito` continua obrigatório para feature e mudança de comportamento, em qualquer projeto que receber o sync. Tarefa simples segue sem plano. Se este plano for aceito sem ressalva, a implementação usa essa regra.
- Ids em inglês, corpo em português: `plan-feature`, `code`, `test`, `code-review`, `pull-request`.
- Packs ficam neste repositório. A escolha de cada projeto fica em `.cursor/minions.json`, no campo `requested`.
- Detecção sugere e não grava. Só `--detect --apply` grava a sugestão. Hexagonal e Atende não entram na sugestão.
- JavaScript entra no pack `typescript`. Não há pack `javascript`.
- O específico do Atende fica no pack `atende`, que exige `java`, `maven` e `java-hexagonal`. `java-hexagonal` e `maven` servem a outros projetos, sem o groupId do Atende.
- Esta entrega já traz os oito packs da tabela e o guia. Gradle, Spring e os demais stacks ficam para outro plano.
- O gancho de custo faz parte do núcleo e entra em todo sync.
- Distribuição continua sendo o script de sync, não um plugin.
- Este trabalho, depois de aceito, não roda o sync no `atende-ai-assistente`. O README só documenta o comando.

## Perguntas em aberto

1. O portão `Status: aceito` deve mesmo valer para todo projeto sincronizado? O padrão recomendado é sim, igual hoje, com a mesma isenção de tarefa simples. Se a resposta for não, o núcleo só oferece a skill `plan-feature` quando a pessoa pedir plano, e a regra deixa de bloquear código.
2. Os ids das skills ficam em inglês, como acima? O padrão recomendado é sim, com `code-review` no lugar de `review`. Se a resposta for português, os ids passam a `planejar`, `codificar`, `testar`, `revisar` e `pull-request`, e a skill de plano muda de nome em relação à regra atual.
3. O específico do Atende fica num pack `atende` que puxa `java`, `maven` e `java-hexagonal`? O padrão recomendado é sim, para um projeto hexagonal genérico não herdar `com.atendeai`. Se a resposta for não, coordenada, pastas e as skills `add-module` e `add-use-case` continuam dentro de `java-hexagonal`, e o comando do Atende volta a ser `--pack java-hexagonal`.

Sem resposta, a implementação segue o padrão recomendado nas três.

## Log

toolkit-generico — O toolkit passa a servir qualquer projeto: núcleo genérico, cinco skills e packs de linguagem que a pessoa escolhe.
