---
name: pull-request
description: Use quando a pessoa pedir para abrir, atualizar ou descrever um pull request. Não use para implementar a mudança.
---

# Pull request

1. Um assunto por pull request quando der para separar. Antes de abrir ou atualizar, rode `python3 .cursor/hooks/secret-scan.py --range <base>...<head>`. Achado: siga a skill `secret-scan` e copie para Riscos.
2. Título no imperativo, dizendo o que muda para quem lê.
3. Corpo com: por que, o que muda, como testar, riscos, e o plano em `plans/` se houver. Se o repositório tiver template, preencha as seções dele.
4. "Como testar" usa o comando que o projeto documenta. Se o projeto não nomear, use o comando `test` resolvido na ordem abaixo.
5. Escreva no idioma do repositório. Se o repositório não mostrar um idioma, use o idioma do pedido.
6. Não afirme teste que não rodou. Se a skill `code-review` já rodou neste trabalho, copie os achados para Riscos, sem revisar de novo.
7. Não faça merge. No Cloud Agent, use a ferramenta de pull request do ambiente. No desktop, use a que o repositório já documenta.

## Comandos

1. O comando que `AGENTS.md` ou o README nomeia para esse fim.
2. Os `commands` dos packs listados em `.cursor/minions.json`, no campo `packs`. Cada valor está em `.cursor/packs/<nome>/pack.json`. Pack `kind: layer` ganha de `kind: language` na mesma chave. Valor nulo não conta. Duas layers com a mesma chave preenchida: pare e mostre as duas.
3. Para `test` apenas, o comando de teste do CI, se o workflow estiver no repositório.
4. Se nada declarar, diga que não há comando. Não invente comando pela extensão do arquivo.
5. Se a regra do pack no contexto mandar trocar o executável pelo gerenciador do lockfile, aplique essa troca. Não há outro placeholder.
