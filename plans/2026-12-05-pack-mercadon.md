# Plano: pack mercadon

Data: 2026-12-05
Repositório: toolkit
Status: proposto

## Objetivo

Acrescentar o pack de produto `mercadon` neste toolkit, no mesmo padrão do `atende`, para publicar o contexto Cursor no repositório `alissoncruz/mercadon` (Mercadinho Digital, venda e delivery).

## Fora de escopo

Não implementa o aplicativo mercadon. Não cria código de domínio, API, UI nem banco. Não altera o pack `atende`. Não detecta `mercadon` a partir de arquivos no `--detect`. Não roda o sync no repositório remoto nesta entrega — só deixa o pack e o comando prontos. Não define stack definitiva sem a confirmação abaixo.

## Decisão aberta (aceitar junto com o Status)

O GitHub `alissoncruz/mercadon` está vazio (sem linguagem, sem arquivos). Na aceitação, gravar na linha `Status: aceito` também a stack, por exemplo:

- `requires`: lista de packs (`typescript`, `python`, `java`+`maven`, etc.)
- se haverá skills exclusivas nesta entrega (padrão: não; só regra + README + `AGENTS.project.md`)

Sem essa linha, a implementação assume pack layer fino: `requires: []`, regra sempre ligada com coordenadas do produto ainda genéricas, sem skills extras.

## Módulos

Muda este toolkit: `packs/mercadon/` (pack.json, rules, README, templates/AGENTS.project.md), `README.md` (tabela Packs e exemplo de sync), `scripts/test-sync.sh` (caso `--pack mercadon`).

Chama o sync existente (`scripts/sync-into-project.sh`, `minions_sync.py`). Não muda o núcleo das skills.

O repositório produto só entra depois, quando alguém rodar:

```bash
scripts/sync-into-project.sh /caminho/do/mercadon --pack mercadon
```

## Passos

1. Criar `packs/mercadon/pack.json` com `kind: layer` e `requires` conforme a decisão aberta.
2. Escrever `packs/mercadon/rules/mercadon.mdc` (`alwaysApply: true`, menos de 40 linhas): produto Mercadon, pastas/coordenadas conhecidas; sem inventar monólito Java se a stack não for essa.
3. Escrever `packs/mercadon/README.md` e `packs/mercadon/templates/AGENTS.project.md` no estilo do pack `atende`.
4. Documentar o pack e o comando de sync no `README.md` do toolkit.
5. Acrescentar caso em `scripts/test-sync.sh`: `--pack mercadon` aplica o pack e os `requires`; núcleo sem pack não traz texto mercadon.
6. Provar com `scripts/test-sync.sh`.

## Como provar

```bash
scripts/test-sync.sh
scripts/sync-into-project.sh /tmp/mercadon-dest --pack mercadon
scripts/check-sync.sh /tmp/mercadon-dest
```

O destino temporário deve ter `.cursor/rules/mercadon.mdc` e o manifesto com `mercadon` (e dependências, se houver).

## Riscos

Sem stack confirmada, a regra de produto fica genérica demais até o app existir. Skills no estilo `add-module` do Atende só fazem sentido depois das pastas reais do mercadon. Hardcode de legado no sync hoje cita só `atende`; mercadon não precisa disso nesta entrega.

## Log

pack-mercadon — Pack de produto mercadon no toolkit, sincronizável com --pack mercadon.
