---
name: test
description: Use ao escrever, alterar ou rodar teste, ou ao fechar uma mudança de comportamento feita pela skill code. Não use em typo sem comportamento.
---

# Testar

1. Use o comando `test` resolvido na ordem abaixo.
2. Cubra a mudança, uma borda e o caminho de falha que a mudança toca. Teste comportamento pela interface pública, no estilo do teste vizinho.
3. Não apague asserção para ficar verde. O teste é determinístico.
4. Se não houver comando, pare e diga isso. Não instale framework novo.
5. Rode o comando focado e relate o resultado. Em mudança visível para a pessoa, percorra o fluxo e diga o que não conseguiu verificar.

## Comandos

1. O comando que `AGENTS.md` ou o README nomeia para esse fim.
2. Os `commands` dos packs listados em `.cursor/minions.json`, no campo `packs`. Cada valor está em `.cursor/packs/<nome>/pack.json`. Pack `kind: layer` ganha de `kind: language` na mesma chave. Valor nulo não conta. Duas layers com a mesma chave preenchida: pare e mostre as duas.
3. Para `test` apenas, o comando de teste do CI, se o workflow estiver no repositório.
4. Se nada declarar, diga que não há comando. Não invente comando pela extensão do arquivo.
5. Se a regra do pack no contexto mandar trocar o executável pelo gerenciador do lockfile, aplique essa troca. Não há outro placeholder.
