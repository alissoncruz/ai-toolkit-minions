# Como acrescentar uma linguagem

Esta pasta não é um pack. O sync ignora `_template` e qualquer pasta sem `pack.json`.

1. Copie `packs/_template/` para `packs/<id>/`. O id é minúsculo, com hífen.
2. Preencha `pack.json` a partir de `pack.json.example`: `name` igual à pasta, `kind` (`language` ou `layer`), `requires` e `commands` (`test`, `lint`, `build`; `null` quando o pack não define).
3. Escreva uma regra `.mdc` em `rules/`. Linguagem usa `alwaysApply: false` e globs. Layer de arquitetura pode usar `alwaysApply: true` e fica com menos de 40 linhas. A primeira frase de uma regra de linguagem é seguir o que o projeto já faz.
4. Skill extra só para fluxo exclusivo daquele stack. A `description` diz quando não usar.
5. Não edite as skills do núcleo para citar a linguagem nova. `code`, `test` e `pull-request` leem `.cursor/packs/<id>/pack.json` depois do sync. `secret-scan` também fica no núcleo.
6. Regra de segredo só se o stack tiver um prefixo que o núcleo não cobre. Grave `secret-rules.toml` ao lado do `pack.json`, com `id`, `description` e `regex`. O sync copia para `.cursor/packs/<id>/secret-rules.toml`. Não repita prefixo do núcleo. O exemplo está em `secret-rules.toml.example`. Id repetido faz o scanner sair com erro.
7. Prove em `scripts/test-sync.sh`, ou num destino temporário: `--pack <id>` copia a regra e o `pack.json`. `requires` apontando para um pack ausente faz o script sair com erro e não escrever. Nome de arquivo repetido com o núcleo ou com outro pack também.
