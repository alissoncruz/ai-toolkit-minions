---
name: code
description: Use ao implementar código de um plano com Status aceito, ou uma tarefa simples de código. Não use se o plano da feature ainda está proposto. Não use quando o pedido é só revisar ou só abrir pull request.
---

# Codificar

1. Se a mudança é feature ou comportamento novo, abra o plano em `plans/`. Sem a linha `Status: aceito`, pare e use a skill `plan-feature`. Não altere esse status.
2. Leia `AGENTS.md` e o código em volta. Siga o padrão, o nome e o tratamento de erro que o projeto já usa. A regra de linguagem entra pelo glob. Não copie o texto do pack para o diff.
3. Faça o menor diff que resolve o pedido. Não refatore de carona. Não crie abstração para um único uso. Não acrescente dependência que o plano não pediu.
4. Valide entrada na borda. Não grave segredo, token nem dado pessoal em código, teste ou log. Antes de `git commit`, use a skill `secret-scan`. Comentário só para restrição que o código não mostra.
5. Resolva `build` e `lint` na ordem abaixo. Rode o que a mudança pode quebrar. Diga o que não rodou.
6. Se o comportamento mudou, use a skill `test` no mesmo trabalho.

## Comandos

1. O comando que `AGENTS.md` ou o README nomeia para esse fim.
2. Os `commands` dos packs listados em `.cursor/minions.json`, no campo `packs`. Cada valor está em `.cursor/packs/<nome>/pack.json`. Pack `kind: layer` ganha de `kind: language` na mesma chave. Valor nulo não conta. Duas layers com a mesma chave preenchida: pare e mostre as duas.
3. Se nada declarar, diga que não há comando. Não invente comando pela extensão do arquivo.
4. Se a regra do pack no contexto mandar trocar o executável pelo gerenciador do lockfile, aplique essa troca. Não há outro placeholder.
