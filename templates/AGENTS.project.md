# Projeto

Contexto genérico do Cursor, vindo do ai-toolkit-minions. A linguagem entra pelos packs escolhidos em `.cursor/minions.json`.

- Seis skills: `plan-feature`, `code`, `test`, `code-review`, `pull-request`, `secret-scan`.
- Segredo no código: o gancho barra a escrita; a skill `secret-scan` avisa, tira o valor e pede a rotação.
- Feature ou mudança de comportamento: skill `plan-feature` e `Status: proposto`. Código só com a linha `Status: aceito`, editada pela pessoa.
- Tarefa simples (typo, rename, um arquivo, formatação, texto curto) faz direto, sem plano e sem subagente.
- Tarefa simples não usa Opus, Fable, GPT-5, `fast`, `xhigh` ou `max`.
- Comando de teste, lint e build sai deste arquivo, do README, ou do `pack.json` do pack escolhido.
- Menor diff que resolve o pedido. Verifique antes de dizer que acabou.
