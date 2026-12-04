# ai-toolkit-minions

Este repositório é o contexto de IA do Cursor para qualquer projeto de software. Não é a aplicação.

- Edite regras, skills, packs e os ganchos de modelo e de segredo aqui.
- O núcleo é genérico. A linguagem fica em `packs/` e só entra no projeto que a pessoa escolhe.
- Rode `scripts/sync-into-project.sh <raiz>` para publicar o núcleo. Acrescente `--pack <nome>` para cada linguagem ou camada.
- Leia `knowledge/INDEX.md` e abra só o arquivo da tarefa.
- Tarefa simples: faça no turno, sem subagente e sem modelo caro. A regra está em `.cursor/rules/token-economy.mdc`.
- Feature ou mudança de comportamento: skill `plan-feature` e `Status: proposto`. Código só com `Status: aceito`, gravado pela pessoa.
