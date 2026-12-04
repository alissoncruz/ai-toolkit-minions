---
name: secret-scan
description: Use antes de criar commit, ao revisar diff ou pull request, ao abrir ou atualizar pull request, e quando o gancho recusar uma escrita por segredo. Não use para implementar feature, para calar achado verdadeiro nem para reescrever histórico por conta própria.
---

# Segredo

Tirar um segredo no meio de uma tarefa já pedida não abre plano novo.

1. Rode `python3 .cursor/hooks/secret-scan.py`. Antes do commit, `--staged`. No pull request, `--range <base>...<head>`. Se a pessoa pedir o histórico inteiro, `--all`. A saída traz regra, arquivo, linha, commit, impressão digital e serviço. Não traz o valor.
2. Sem achado, diga isso numa linha e siga.
3. No chat, e num comentário se o pull request já existe, cite regra, arquivo, linha, commit e serviço. Escreva que o valor foi omitido e que a credencial precisa ser revogada. Comentário, corpo do PR e mensagem de commit não levam o segredo. Se o CI já comentou o mesmo achado, não comente de novo.
4. Siga a remediação abaixo. Pare no que pede confirmação.
5. Na skill `pull-request`, o achado entra em Riscos. O PR não fica descrito como limpo.

## Sem perguntar

- O gancho recusa a escrita, o commit e o push.
- Commit local deste trabalho, ainda não enviado: refaça esses commits sem o valor antes de qualquer push. O remoto ainda não recebeu esse commit.
- Segredo já enviado ou já no pull request: comente na hora e grave um commit novo que tira o valor da ponta do branch.
- Troque o valor por leitura de variável de ambiente, no estilo do código vizinho. O nome sai da chave, nunca do valor. Não acrescente SDK nem cofre. Se existir `.env.example`, acrescente o nome com valor vazio. Não crie `.env` e não commite `.env`.
- Arquivo `.env` vazado e `.gitignore` sem `.env`: acrescente a linha.
- Diga no chat qual serviço a regra identificou. A rotação é da pessoa. Apagar o valor não invalida a credencial: ela continua no histórico.

## Perguntar antes

- Reescrever histórico e qualquer force-push.
- Revogar ou girar a credencial no serviço.
- Copiar o template `secret-scan.yml` para `.github/workflows/` de um projeto. Neste toolkit o workflow já está ligado. No projeto sincronizado o arquivo fica em `.cursor/templates/secret-scan.yml`.
- Instalar `.cursor/hooks/secret-scan-git.sh` em `.git/hooks`.
- Gravar `.secret-scan-allow` ou marcar `gitleaks:allow`. Os dois só depois que a pessoa disser que o achado é falso. Se o projeto já tiver `.gitleaks.toml`, mantenha `useDefault = true` e acrescente o mesmo allowlist. Não use allowlist para conseguir commitar.

Histórico completo do conjunto do gitleaks, quando a pessoa pedir e o binário estiver instalado: `gitleaks detect --source . --redact`. O check do pull request olha só o intervalo do PR.
