# Pack atende

Camada do produto AtendeAI. Exige `java`, `maven` e `java-hexagonal`. O sync acrescenta os três quando o pedido é só `atende`.

```bash
scripts/sync-into-project.sh /caminho/do/atende-ai-assistente --pack atende
```

O mapa abaixo é para quem mantém o pack. O agente, dentro do produto, abre um arquivo só quando a tarefa muda fronteira ou stack. Os caminhos são do repositório do produto.

| Tarefa | Arquivo |
| --- | --- |
| Fronteira entre módulos | `docs/architecture/BOUNDARIES.md` |
| Monólito modular | `docs/adr/0001-modular-monolith.md` |
| Hexagonal | `docs/adr/0002-hexagonal.md` |
| DDD | `docs/adr/0003-ddd.md` |
| CQRS | `docs/adr/0004-cqrs-seletivo.md` |
| Mapa de módulos | `MODULES.md` |
| Visão da estrutura | `ARCHITECTURE.md` |
| Testes | `docs/architecture/TESTING.md` |
| Log e métricas | `docs/architecture/OBSERVABILITY.md` |
| Fases do MVP | `docs/modules/MVP.md` |

Para colar o resumo no chat do produto, copie `templates/AGENTS.project.md` deste pack para `AGENTS.md` na raiz do produto. O sync não sobrescreve um `AGENTS.md` que já existe. A cópia sincronizada fica em `.cursor/templates/atende/AGENTS.project.md`.
