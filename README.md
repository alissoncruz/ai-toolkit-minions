# ai-toolkit-minions

Contexto de IA do Cursor para qualquer projeto de software. Este repositório não é a aplicação.

Quem abre esta pasta no Cursor recebe o núcleo: três regras sempre ligadas, seis skills e os ganchos que barram modelo caro em tarefa sem marcador e segredo na escrita, no commit e no push. Linguagem, build e arquitetura ficam em packs e só entram no projeto que a pessoa escolhe.

## Usar no Cursor

1. Clone o repositório e abra a pasta no Cursor: **File → Open Folder**.
2. Aceite o workspace como confiável. Sem isso, os ganchos não rodam.
3. Abra um chat novo do Agent. Um chat antigo não carrega regras que acabaram de entrar.
4. Confira em **Cursor Settings → Rules** as regras do projeto: `engineering`, `plan-before-feature` e `token-economy`, sempre ligadas. Regra de linguagem não aparece aqui, porque os packs ficam fora de `.cursor/`.
5. No dia a dia, escolha **Composer** ou **Grok** no seletor do chat. Tarefa simples (typo, um arquivo, formatação, texto curto) fica nesse chat, sem subagente.
6. Antes de uma feature ou mudança de comportamento, o agente usa a skill `plan-feature`, grava o plano em `plans/` com `Status: proposto` e para. O código só começa num chat seguinte, depois que você trocar essa linha para `Status: aceito`. O agente não aceita o plano. Na entrega, uma linha entra no fim de [`features.log`](features.log). Typo, rename e ajuste de um arquivo não passam por plano.
7. As outras skills entram pelo pedido: `code`, `test`, `code-review`, `pull-request` e `secret-scan`. Também dá para chamá-las com `/`.

O mapa do que ler em cada tarefa está em [`knowledge/INDEX.md`](knowledge/INDEX.md). O agente deve abrir um arquivo por vez.

## Usar noutro projeto

Publique a cópia na raiz do projeto:

```bash
scripts/sync-into-project.sh /caminho/do/projeto
scripts/sync-into-project.sh /caminho/do/projeto --pack python
scripts/sync-into-project.sh /caminho/do/projeto --pack java --pack maven
scripts/sync-into-project.sh /caminho/do/projeto --detect
scripts/sync-into-project.sh /caminho/do/atende-ai-assistente --pack atende
```

O primeiro comando copia só o núcleo e imprime uma sugestão, se achar arquivos marcadores. Não grava essa sugestão. `--detect` só imprime. `--detect --apply` grava a sugestão e sincroniza. Detecção não sugere `java-hexagonal` nem `atende`.

A escolha fica em `.cursor/minions.json`, no campo `requested`. Dá para editar esse campo à mão e rodar o sync de novo, sem flags. O script resolve `requires` e grava a lista aplicada em `packs`. `--pack atende` sozinho aplica `java`, `maven`, `java-hexagonal` e `atende`. `--core-only` limpa os packs.

O sync apaga, no destino, só o arquivo que o manifesto anterior listava e que a seleção nova não tem. Arquivo que o projeto criou e que o manifesto não cita permanece. Um destino sem manifesto que ainda tem `rules/java-hexagonal.mdc` (cópia antiga deste toolkit) faz o script parar até receber `--pack atende` ou `--core-only`. Se `hooks.json` do destino difere do núcleo e não está no manifesto, o script para sem sobrescrever.

Para conferir a cópia:

```bash
scripts/check-sync.sh /caminho/do/projeto
```

Não copie `.cursor/` de volta para cá: a fonte é este repositório. O sync não copia `features.log`, `plans/` nem `AGENTS.md`. Se quiser o resumo sempre visível no chat do projeto, cole [`templates/AGENTS.project.md`](templates/AGENTS.project.md) como `AGENTS.md` da raiz quando o projeto ainda não tiver o seu. O pack `atende` traz outro modelo, em `packs/atende/templates/AGENTS.project.md`.

## Packs

| Pack | Tipo | O que cobre |
| --- | --- | --- |
| `java` | linguagem | `.java`. Sem comando de build. |
| `kotlin` | linguagem | `.kt` e `.kts`. Sem comando de build. |
| `python` | linguagem | `.py`. Teste `pytest`. |
| `typescript` | linguagem | TypeScript e JavaScript. Comandos `npm`, trocados pelo lockfile. |
| `go` | linguagem | `.go`. Teste, vet e build do Go. |
| `maven` | camada | `pom.xml` e comandos Maven. Sem coordenada de produto. |
| `java-hexagonal` | camada | Arquitetura hexagonal. Exige `java`. |
| `atende` | camada | Coordenadas e pastas do AtendeAI. Exige `java`, `maven` e `java-hexagonal`. |

Para acrescentar outra linguagem, siga [`packs/_template/README.md`](packs/_template/README.md). Gradle, Spring e outros stacks ainda não têm pack.

As skills `code`, `test` e `pull-request` não citam um runner. A ordem é: o comando que o `AGENTS.md` ou o README do projeto nomeia; depois o `commands` do pack, com camada ganhando de linguagem; para teste, o comando do CI se o workflow estiver no repositório. Se nada declarar, a skill diz que não há comando.

## O que cada arquivo faz

| Caminho | Para que serve |
| --- | --- |
| `.cursor/rules/engineering.mdc` | Menor diff, seis skills, verificar antes de concluir. Entra em todo chat. |
| `.cursor/rules/plan-before-feature.mdc` | Feature nova começa pelo plano. Entra em todo chat. |
| `.cursor/rules/token-economy.mdc` | Tarefa simples não usa modelo caro nem subagente. Entra em todo chat. |
| `.cursor/skills/plan-feature` | Escreve o plano em `plans/` e não implementa. |
| `.cursor/skills/code` | Implementa no padrão do projeto. |
| `.cursor/skills/test` | Escreve e roda o teste com o comando resolvido. |
| `.cursor/skills/code-review` | Revisão por gravidade, sem reescrever. |
| `.cursor/skills/pull-request` | Abre ou descreve o pull request. |
| `.cursor/skills/secret-scan` | Avisa segredo commitado, tira o valor do código e pede a rotação. |
| `.cursor/hooks/model-cost-guard.py` | Troca ou recusa subagente em modelo caro quando a tarefa não tem marcador. |
| `.cursor/hooks/secret-scan.py` | Recusa escrita, commit e push quando o conteúdo parece segredo. |
| `packs/` | Linguagem e camada, aplicadas só no sync. |
| `features.log` | Uma linha por feature entregue. Não entra na cópia do sync. |
| `knowledge/INDEX.md` | Onde buscar cada documento deste toolkit. |

Modelo caro, para o gancho: slug com `opus`, `fable` ou `gpt-5`; slug com `xhigh`, `max` ou `fast`; Sonnet em `high`. Uma tarefa difícil só usa esses modelos se o texto dela tiver, numa linha sozinha, `complexidade: alta` (mudança que cruza fronteira do sistema ou bug sem causa óbvia) ou `modelo-pedido` (a pessoa pediu o modelo pelo nome).

## Segredo

O gancho `secret-scan` recusa escrita, `git commit` e `git push` quando o conteúdo parece token, chave, senha ou connection string. A skill `secret-scan` avisa, tira o valor do código e pede a rotação. Apagar o valor não invalida a credencial: ela continua no histórico até ser revogada.

O workflow `.github/workflows/secret-scan.yml` roda neste repositório. O sync copia o mesmo arquivo para `.cursor/templates/secret-scan.yml` do projeto e não liga o check. A skill pergunta antes de copiar o template para `.github/workflows/`.

Quem quiser o pre-commit local chama `.cursor/hooks/secret-scan-git.sh` a partir do próprio `.git/hooks/pre-commit`. O sync não instala esse hook.

Histórico inteiro, só quando a pessoa pedir:

```bash
python3 .cursor/hooks/secret-scan.py --all
gitleaks detect --source . --redact
```

O check do pull request olha só os commits daquele intervalo. Falso positivo fica em `.secret-scan-allow` (impressão digital) ou na linha, com `gitleaks:allow`, depois que a pessoa confirmar. Um pack pode somar regras em `secret-rules.toml`. Os packs atuais não trazem esse arquivo.

## Alterar o contexto

Edite os arquivos aqui e abra um chat novo para ver o efeito. Se o projeto já recebeu uma cópia, rode de novo `scripts/sync-into-project.sh`.
