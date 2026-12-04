---
name: code-review
description: Use quando a pessoa pedir revisão, code review, ou para olhar um diff ou pull request. Também antes de abrir pull request, se a pessoa pediu revisão. Não use para implementar a correção.
---

# Revisar

1. Leia o diff e o intento. Relato começa pelos achados, nesta ordem: defeito, risco, nit.
2. Confira correção, teste faltando, segurança (autorização, injeção, segredo), erro, compatibilidade de API e escopo. Achado de `python3 .cursor/hooks/secret-scan.py` no diff é defeito. Siga a skill `secret-scan`.
3. Se a mudança pedia o comando `test` ou `lint` resolvido pelos packs em `.cursor/minions.json` e o trabalho não relata esse comando, registre como risco.
4. Não peça nit que um formatador já cobre. Não reescreva o código.
5. Se não houver achado, diga isso e o risco que ainda resta.
