---
name: plan-feature
description: Use antes de implementar feature ou mudança de comportamento. Também quando um plano em plans/ ainda está proposto e a pessoa pede para implementar. Não use para typo, rename, um arquivo, formatação ou texto curto.
---

# Criar o plano

Não altere código de produção. Não rode a implementação. A saída é um markdown.

1. Confirme o repositório que vai receber a mudança. O plano fica em `plans/` desse repositório.
2. Se existir `knowledge/INDEX.md`, leia só o arquivo que ele indicar para a tarefa.
3. Se existir `.cursor/minions.json`, cite os packs do campo `packs` na seção Módulos.
4. Copie a forma de `templates/PLAN.md` se o projeto tiver esse arquivo. Senão, use `.cursor/templates/PLAN.md`.
5. Grave `plans/AAAA-MM-DD-slug.md`. O slug é curto, em minúsculas, com hífen.
6. Preencha em frases curtas: objetivo, fora de escopo, módulos, passos, como provar, riscos. Na seção Log, deixe a frase exata `slug — o que a feature faz`. Não crie nem edite `features.log`.
7. Deixe `Status: proposto`. Não troque para `aceito`.
8. Pare. Diga o caminho do arquivo. O código só começa noutro chat, depois que a pessoa gravar `Status: aceito`. Na entrega, essa frase ganha a data e entra em `features.log`.
