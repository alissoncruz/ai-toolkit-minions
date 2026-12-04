# Plano: detectar segredo commitado

Data: 2026-12-04
Repositório: toolkit
Status: proposto

## Objetivo

O núcleo passa a impedir que o agente grave token, chave de API, chave de sessão, chave privada, senha ou connection string, avisa no pull request quando um segredo já entrou no git e tira esse valor do código atual. A credencial só deixa de valer quando o dono a revoga.

## Fora de escopo

Não revoga credencial em GitHub, AWS, Stripe, Slack nem em outro serviço. Não reescreve histórico e não faz force-push. Não instala workflow nem hook de git no projeto consumidor durante o sync. Não roda o sync no `atende-ai-assistente`. Não verifica segredo na internet. Não copia o conjunto inteiro de regras do gitleaks para o gancho local. Não varre binário, git LFS nem arquivo acima de 1 MiB. Não bloqueia leitura de arquivo. Não cria bypass do tipo `SKIP=`. Não muda `pack.json` nem a resolução de `test`, `lint` e `build`. Não edita `features.log` nesta entrega de plano.

## Módulos

Este repositório não tem `.cursor/minions.json`. A mudança é do núcleo.

Entram o motor `.cursor/hooks/secret-scan.py`, as regras `.cursor/hooks/secret-rules.toml`, a skill `secret-scan` e o registro no `hooks.json`, ao lado do gancho de custo. `code`, `code-review`, `pull-request` e `engineering.mdc` ganham um apontamento curto. `README.md`, `AGENTS.md`, `knowledge/INDEX.md`, `templates/AGENTS.project.md` e `packs/_template/README.md` descrevem a skill e o arquivo opcional do pack.

`scripts/minions_sync.py` passa a copiar `templates/secret-scan.yml` para `.cursor/templates/` e, se o pack tiver, `secret-rules.toml` para `.cursor/packs/<nome>/`. `scripts/test-secret-scan.py` e `scripts/test-sync.sh` cobrem isso. O workflow do próprio toolkit fica em `.github/workflows/secret-scan.yml`.

Os packs já existentes não ganham regra nova. Linguagem específica entra só quando um pack tiver um `secret-rules.toml`.

## Realidade

Apagar o valor do último commit, do arquivo ou do diff líquido do pull request não torna a credencial segura. Ela continua nos commits antigos, no reflog, no fork e em qualquer clone ou cache que já a tenha recebido. O aviso e a troca no código atual são contenção. A correção é revogar e girar a chave.

Reescrever histórico (`git filter-repo`, BFG ou rebase de commit já enviado) e o force-push que isso exige ficam para um pedido explícito do dono. O agente não executa esse push.

O gancho do Cursor só roda em workspace confiável. Commit feito fora do agente, ou com o gancho desligado, só aparece no hook de git opcional e no CI.

## Camadas

Quatro camadas. Nenhuma sozinha cobre o caso.

| Camada | Quando atua | O que garante |
| --- | --- | --- |
| Gancho `preToolUse` | Antes de `Write`, `StrReplace` e `EditNotebook` | O agente não grava o segredo no arquivo. `failClosed: true`. |
| Gancho `beforeShellExecution` | Em `git commit` e `git push`, e em qualquer comando cujo texto já tenha um segredo de alta confiança | O segredo não entra no commit nem sobe no remoto. O gate de git é `failClosed: true`. A varredura do texto dos outros comandos é de melhor esforço, com `failClosed: false`, para um defeito do script não travar o shell inteiro. |
| Skill `secret-scan` | Antes do commit, na revisão e ao abrir ou atualizar o pull request. Também quando o gancho recusa. | Mesmo procedimento: achar, mascarar o relato, tirar o valor do código, pedir a rotação. Cobre sessão em que o gancho não rodou. |
| CI com o binário do gitleaks | Pull request e push na branch padrão, no toolkit sempre; nos outros projetos só depois que a pessoa aceitar o template | Comentário no pull request e check vermelho mesmo se o commit não passou pelo agente. |

O gancho local é um conjunto pequeno e testado de regras de alta confiança: prefixo conhecido (`ghp_`, `github_pat_`, `sk_live_`, `xoxb-`, `xoxp-`, `AKIA` e a secret key da AWS), bloco `PRIVATE KEY`, JWT longo, connection string com senha e atribuição (`api_key`, `secret`, `token`, `password`, `session`) com entropia alta. O CI usa as regras padrão do gitleaks, versão 8 pinada na implementação. Os dois podem divergir. Falha do CI continua sendo defeito mesmo se o gancho local ficou quieto. O gancho não chama a rede e não envia o candidato para "verificar se está vivo".

Não usar `gitleaks/gitleaks-action`. Organização no GitHub precisa de `GITLEAKS_LICENSE`. O workflow baixa o binário aberto, pinado por tag, e comenta com `GITHUB_TOKEN`. O gitleaks está em manutenção só de correção; trocar o motor do CI fica para outro plano.

## Estrutura proposta

```text
ai-toolkit-minions/
  .cursor/
    hooks.json
    hooks/
      model-cost-guard.py
      secret-scan.py
      secret-rules.toml
      secret-scan-git.sh
    skills/
      secret-scan/SKILL.md
      code/SKILL.md
      code-review/SKILL.md
      pull-request/SKILL.md
    rules/
      engineering.mdc
  .github/workflows/
    secret-scan.yml
  templates/
    secret-scan.yml
  scripts/
    minions_sync.py
    test-secret-scan.py
    test-sync.sh
  packs/
    _template/
      README.md
      secret-rules.toml.example
    <id>/
      secret-rules.toml    # opcional; os packs atuais não trazem
```

`secret-scan-git.sh` vai no sync porque mora em `.cursor/hooks/`. Ele não entra no `hooks.json`. Quem quiser o pre-commit local chama esse script a partir do próprio `.git/hooks/pre-commit`. O sync não grava `core.hooksPath` e não mexe em `.git/hooks`.

## Skill

Id `secret-scan`. Sem `paths`. `description`: usar antes de criar commit, ao revisar diff ou pull request, ao abrir ou atualizar pull request, e quando o gancho recusar uma escrita. Não usar para implementar feature, para calar achado verdadeiro nem para reescrever histórico por conta própria.

Passos da skill:

1. Rodar `python3 .cursor/hooks/secret-scan.py`. Antes do commit, `--staged`. No pull request, `--range <base>...<head>`. Se a pessoa pedir o histórico inteiro, `--all`. A saída JSON não traz o valor, só regra, arquivo, linha, commit e impressão digital.
2. Se não houver achado, dizer isso numa linha e seguir.
3. Relatar no chat e, se já existir pull request, num comentário: regra, arquivo, linha, commit e a frase de que o valor foi omitido e precisa ser revogado. O texto do comentário, do corpo do PR e da mensagem de commit não contém o segredo.
4. Seguir a seção Remediação. Parar no que exige pergunta.
5. No `pull-request`, um achado entra em Riscos. O PR não é descrito como limpo.

`code` ganha uma frase: antes de `git commit`, usar esta skill. `code-review` trata achado do scanner como defeito. `pull-request` roda o scanner no intervalo do PR antes de abrir ou atualizar. `engineering.mdc` troca "cinco skills" pela lista com `secret-scan` e uma frase: o gancho barra a escrita; a skill avisa, tira o valor e pede a rotação.

Tirar um segredo no meio de uma tarefa já pedida não abre plano novo.

## Gancho

`secret-scan.py` lê JSON no stdin e devolve JSON no stdout, no mesmo contrato do gancho de custo. Modos: `pre-tool`, `before-shell`, e os modos de CLI `--staged`, `--range`, `--all`.

`pre-tool` percorre toda string de `tool_input`. Não reescreve o conteúdo com `updated_input`: recusa. A mensagem cita a regra e o caminho e manda usar a skill. Não repete o valor.

`before-shell` em commit olha `git diff --cached`. Em push, olha só os commits que ainda não estão no remoto. Não varre o histórico inteiro a cada push. Recusa o comando se houver achado. Comando que não é git passa se o próprio texto não contiver segredo de alta confiança. Stdout e stderr do gancho não imprimem o diff.

Timeout de 10s na escrita e 20s no git. Crash, timeout ou JSON inválido no gate de escrita e no gate de git bloqueiam, porque o Cursor abre a ação quando o script quebra e `failClosed` está desligado. O matcher de escrita é `Write|StrReplace|EditNotebook`. Se o editor enviar outro nome, o gate de `git commit` continua valendo. Confirmar o `tool_name` real na implementação.

O gancho não remove o segredo. Remover pede juízo sobre o nome da variável. Ele só impede a gravação e o envio.

## CI e aviso no pull request

O aviso imediato tem dois emissores.

- O agente, no mesmo turno em que abre ou atualiza o pull request, comenta pela ferramenta de PR do ambiente. Se o check do CI já comentou o mesmo achado, não comenta de novo.
- O workflow, em `pull_request` e em `push` da branch padrão. Comentário só no evento de pull request. No push da branch padrão, o check vermelho e o resumo do job bastam. Permissões: `contents: read` e `pull-requests: write`. `fetch-depth: 0`. O scan do PR usa só os commits do intervalo, para repositório antigo não ficar vermelho por vazamento antigo. O comando de histórico completo fica documentado e só roda quando a pessoa pedir.

O comentário do CI lista regra, arquivo, linha e commit. O campo do segredo é descartado. O relatório não vira artifact. Falha ao comentar não muda o exit code: o check continua vermelho. Evento `pull_request`, nunca `pull_request_target`.

O sync copia o template para `.cursor/templates/secret-scan.yml` e não para `.github/workflows/` do destino. A skill pergunta antes de copiar o template para `.github/workflows/` de um projeto. O próprio toolkit recebe o workflow nesta entrega, para os pull requests daqui já terem o check.

Push protection do GitHub, quando a pessoa ligar nas configurações do repositório, soma com este desenho. O toolkit não liga essa opção por arquivo.

## Falso positivo

O scanner local ignora valor que é claramente placeholder: `changeme`, `example`, `your-*`, `replace-me`, `dummy`, `fake`, `redacted`, `xxx`, `<token>` e string de um caractere só. Atribuição genérica só dispara com tamanho mínimo e entropia acima do limiar coberto por teste. Prefixo conhecido dispara pela forma, sem exigir entropia. Diretório de teste não entra em allowlist global.

Marcador na mesma linha, `gitleaks:allow`, vale para o scanner local e para o gitleaks. Um comentário serve às duas camadas.

Allowlist do projeto, na raiz, arquivo `.secret-scan-allow`: uma impressão digital por linha e um comentário com o motivo. A impressão é o hash de regra, caminho e linha, não o segredo. O sync não cria nem apaga esse arquivo.

`.gitleaks.toml` do projeto só nasce quando a pessoa adota o CI ou confirma um falso positivo que o gitleaks ainda marcaria. O arquivo mantém `useDefault = true` e acrescenta o allowlist. O scanner local não interpreta o toml do gitleaks.

O agente só grava allowlist ou `gitleaks:allow` depois que a pessoa disser que aquele achado é falso. Não usa allowlist para conseguir commitar.

Os testes do motor montam o segredo de exemplo por concatenação, para o próprio arquivo de teste não carregar o valor contíguo.

## Remediação

O que o agente faz sem perguntar:

- O gancho recusa a escrita, o commit e o push.
- Se o segredo está só em commit local deste trabalho, ainda não enviado, o agente refaz esses commits sem o valor antes de qualquer push. Não é force-push: o remoto nunca recebeu o commit.
- Se o segredo já foi enviado ou já está no pull request, o agente comenta na hora e grava um commit novo que tira o valor da ponta do branch.
- A troca usa o jeito que o código vizinho já lê configuração. Se o projeto já tem helper de cofre, usa esse helper. Se não tem, lê variável de ambiente, com nome tirado da chave (`API_KEY`), nunca do valor. Não acrescenta SDK. Se existir `.env.example`, acrescenta o nome com valor vazio. Não cria `.env` e não commita `.env`.
- Se o arquivo vazado é `.env` e o `.gitignore` ainda não cita `.env`, acrescenta essa linha.
- Diz no chat qual serviço a regra identificou e que a rotação é do dono.

O que o agente pergunta antes:

- Reescrever histórico e qualquer force-push.
- Revogar ou girar a credencial no serviço.
- Copiar o workflow para `.github/workflows/` de um projeto.
- Instalar `secret-scan-git.sh` em `.git/hooks`.
- Incluir impressão digital no allowlist ou marcar `gitleaks:allow`.

O que o agente não faz:

- Imprimir o segredo no comentário, no corpo do PR, na mensagem de commit, no log ou no chat.
- Tratar a ponta limpa como correção suficiente.
- Force-push.
- Enviar o candidato para fora para conferir se a chave responde.

## Sync e packs

`core_files()` inclui `templates/secret-scan.yml`. `pack_files()` inclui `secret-rules.toml` do pack quando o arquivo existe, no caminho `.cursor/packs/<nome>/secret-rules.toml`. Nome repetido com o núcleo ou com outro pack continua sendo erro. Pasta sem esse arquivo segue igual.

O motor carrega as regras do núcleo e, em seguida, o `secret-rules.toml` de cada pack listado em `.cursor/minions.json`, no campo `packs`. Regra de pack soma. Não substitui a do núcleo. Id repetido faz o scanner sair com erro.

O exemplo em `packs/_template/secret-rules.toml.example` mostra uma regra com `id`, `description` e `regex`. O guia diz para não repetir prefixo que o núcleo já cobre e para não editar a skill `secret-scan` por causa de uma linguagem. Os oito packs atuais ficam sem o arquivo.

Projeto que já sincronizou recebe o gancho no próximo sync: `hooks.json` está no manifesto e o sync o substitui pela versão do núcleo. Esse é o comportamento atual do sync. Gancho que a pessoa tiver escrito no mesmo `hooks.json` sai nessa substituição.

## Passos

1. Gravar o motor, `secret-rules.toml` e `scripts/test-secret-scan.py`. Provar recusa, placeholder, marcador, allowlist e relato sem o valor.
2. Registrar os dois ganchos no `hooks.json`, com `failClosed` como na tabela de camadas. O script de git fica ao lado, sem entrar no `hooks.json`.
3. Gravar a skill `secret-scan` e o apontamento em `code`, `code-review`, `pull-request` e `engineering.mdc`.
4. Atualizar `README.md`, `AGENTS.md`, `knowledge/INDEX.md`, `templates/AGENTS.project.md` e `packs/_template/README.md`.
5. Ensinar o sync a copiar o template e o `secret-rules.toml` opcional. Estender `scripts/test-sync.sh`.
6. Gravar `templates/secret-scan.yml` e o mesmo workflow em `.github/workflows/secret-scan.yml` deste repositório.
7. Rodar `scripts/test-secret-scan.py`, `scripts/test-model-cost-guard.py` e `scripts/test-sync.sh`.

## Como provar

`scripts/test-secret-scan.py` termina com `secret-scan: ok` e mostra:

- chave privada, token no formato `ghp_` e `sk_live_`, par AWS, connection string com senha e atribuição de alta entropia recusam a escrita;
- placeholder e linha com `gitleaks:allow` passam;
- impressão digital listada em `.secret-scan-allow` passa só aquele achado;
- a saída padrão do gancho não contém o valor montado no teste;
- `git commit` com índice limpo passa; índice com segredo recusa;
- regra extra de um pack temporário dispara, e id repetido faz o scanner sair com erro.

`scripts/test-sync.sh` mostra que o destino recebe `secret-scan.py`, `secret-rules.toml` e `templates/secret-scan.yml`, que um pack com `secret-rules.toml` copia esse arquivo para `.cursor/packs/<nome>/`, e que sync sem esse arquivo no pack não cria regra de linguagem. `scripts/test-model-cost-guard.py` continua em `model-cost-guard: ok`.

Um plano com `Status: proposto` deixa `features.log` intocado.

## Riscos

`failClosed` no gate de escrita e no de git trava o agente se o script quebrar ou estourar o timeout. O caminho rápido de allow e o teste do gancho existem para isso não ser o caso comum. A varredura dos outros comandos de shell, a de melhor esforço, fica aberta de propósito.

Escrever por redireção de shell que não carrega o segredo no texto do comando, ou por uma ferramenta de edição com outro `tool_name`, passa do `preToolUse`. O `git commit` é o segundo portão. Fora do Cursor, só o pre-commit opt-in e o CI vêem o commit.

O conjunto local é menor que o do gitleaks. Senha curta e de baixa entropia não dispara no gancho. O CI e a revisão humana continuam necessários.

Dois allowlists (`.secret-scan-allow` e `.gitleaks.toml`) podem divergir. A skill, depois do ok da pessoa, atualiza os dois quando o projeto já tem CI.

Comentário em pull request vindo de fork pode falhar por permissão do `GITHUB_TOKEN`. O check mesmo assim falha.

O próximo sync substitui `hooks.json` do destino. Projeto que editou esse arquivo perde a edição.

Adotar o CI num repositório que já vaza segredo nos commits do PR deixa o check vermelho até a rotação e a limpeza daquele intervalo. É o efeito esperado. Por isso o workflow não entra sozinho no projeto consumidor.

O gancho não roda se o workspace não for confiável. O README já diz isso para o gancho de custo; a frase passa a valer para os dois.

## Decisões

- A skill é do núcleo, sexta skill, id em inglês e corpo em português. O procedimento não fica só dentro de `code-review`.
- O gancho local é Python, sem binário e sem rede. O CI é gitleaks 8 pinado, não a action oficial com licença.
- O agente limpa a ponta do branch já enviado e comenta no pull request sem perguntar. Histórico, force-push, rotação externa, CI no projeto alheio, hook de git e allowlist pedem confirmação.
- O check do PR olha o intervalo do PR. Histórico completo é comando à parte.
- Nenhum pack atual ganha regex própria. O ponto de extensão fica no sync e no guia.
- Esta entrega, depois de aceita, não sincroniza outro repositório.

## Perguntas em aberto

1. No pull request já enviado, o agente comenta e grava sozinho o commit que troca o segredo por variável de ambiente. Se a preferência for só avisar e esperar um "pode remover", diga antes de aceitar.
2. Projeto sem cofre e sem leitura de ambiente no código vizinho usa variável de ambiente e não ganha SDK. Se houver um cofre obrigatório, nomeie-o.
3. O workflow entra neste toolkit. Nos outros repositórios o sync só deixa o template e a skill pergunta antes de ativar. Se algum projeto, inclusive o Atende, deve receber o workflow nesta entrega, nomeie-o. Sem resposta, nenhum outro repositório é sincronizado.

## Log

secret-scan — O agente e o CI barram segredo commitado, avisam no pull request e tiram o valor do código; a credencial continua exposta até ser revogada.
