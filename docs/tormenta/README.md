# Tormenta 20 — levantamento de requisitos (Arena TTRPG)

Documentação para **implementação confiável** da ficha e regras do jogo Tormenta 20 no módulo `backend/app/games/tormenta` e `frontend/games/tormenta/`.

## Ordem de leitura

| Ficheiro | Conteúdo |
|----------|----------|
| [00-visao-e-fontes-legais.md](00-visao-e-fontes-legais.md) | Escopo, direitos autorais, como usar o livro sem copiar tabelas |
| [01-indice-livro-planilhas-e-rastreabilidade.md](01-indice-livro-planilhas-e-rastreabilidade.md) | Índice do livro ↔ planilhas no repo ↔ artefactos de código |
| [02-inventario-tabelas-regras-por-secao.md](02-inventario-tabelas-regras-por-secao.md) | Inventário de tabelas/regras (páginas a confirmar; tipo de implementação) |
| [03-requisitos-funcionais-backlog.md](03-requisitos-funcionais-backlog.md) | RFs priorizados e critérios de aceite |
| [04-catalogos-dinamicos-roadmap.md](04-catalogos-dinamicos-roadmap.md) | Talentos, magias, equipamento, habilidades — catálogos dinâmicos |
| [05-contrato-dados-ficha-json-e-api.md](05-contrato-dados-ficha-json-e-api.md) | `ficha_json`, colunas SQL, `foto_url`, evolução da API |
| [06-trilha-levantamento-por-capitulo.md](06-trilha-levantamento-por-capitulo.md) | Checklist ao folhear o livro capítulo a capítulo |
| [07-requisitos-grimorio-mb-144-209.md](07-requisitos-grimorio-mb-144-209.md) | Grimório MB: regras p.144–145, lista p.150–209, RFs e fases (paridade D&D 3.5) |
| [08-grimorio-g0-g2-fechamento.md](08-grimorio-g0-g2-fechamento.md) | Checklist G0–G2 fechado; G4/G5 próximos passos |
| [tabelas/README.md](tabelas/README.md) | JSONs de dados (estrutura; valores a partir do livro) |

## Ferramentas de requisitos (genérico RPG)

- Prompt: [.github/prompts/levantamento-requisitos-rpg.prompt.md](../../.github/prompts/levantamento-requisitos-rpg.prompt.md)
- Skill: [.github/skills/rpg-requirements-analysis/SKILL.md](../../.github/skills/rpg-requirements-analysis/SKILL.md)

## HA restante (29 dez 2026)

Com `suplemento=herois_arton`:

- HA-5b: as 36 distinções têm árvore de poderes (nomes mecânicos; texto do livro fora do repositório).
- HA-5f: só mestre ou administrador altera `admissao_concluida`.
- HA-6d/e: catálogos de capangas e veículos na ficha.
- HA-7: magias HA no grimório (`GET /tormenta/regras/magias?suplemento=herois_arton`) e itens mágicos específicos no catálogo de relíquias.
- HA-8: complicações, faixa etária, papel no grupo, objetivo heroico e prato especial na ficha. A campanha grava `regras_opcionais_ativas`. Efeitos críticos têm consulta por tipo, local e severidade.
- HA-7c/d/e/f: a ficha grava a base com tipo, porte e cômodos (uma mobília cada; sala de estar até três). Tabelas de item inteligente, maldições e artefatos não fabricáveis.
- HA-8h: Domínios persistem em `tormenta_dominios`, com catálogo de terrenos, cortes, popularidade e construções.

### Produção (29 dez 2026)

HA-5 a HA-8 estão em `feature/salva` (`46db436`, PR #147). O PR #148 só registrou a pausa. Smoke só leitura: dashboard, ficha, grimório MB, regras opcionais da campanha e painel de Domínios. Ainda não havia domínio cadastrado em produção.

### Próximos passos de Tormenta

1. Turno de domínio com as ações da mesa (construir, recrutar, governar e as demais da p. 324) — implementado nesta branch, com duas ações por turno e tropas no histórico.
2. Motor de resistência à magia já existe na API e na arena; manter o lembrete de RM e o teste Fort/Ref/Von.

## Estado atual no código

- CRUD de personagens: ver [backend/app/games/tormenta/README.md](../../backend/app/games/tormenta/README.md).
- **Arquitetura Tormenta no Arena** (Postgres vs JSON de regras, catálogos MB via API, sem duplicar dados de catálogo no frontend): skill do repositório [`.cursor/skills/tormenta-20-arena-arquitetura-e-regras/SKILL.md`](../../.cursor/skills/tormenta-20-arena-arquitetura-e-regras/SKILL.md).
- Planilhas de referência visual na raiz do repo: `planilha-tormenta.png`, `planilha-tormenta2.png`, `planilha-tormenta3.png`.

## Fluxo de trabalho recomendado

1. Confirmar **número de página** de cada tabela no **teu** exemplar físico ou PDF licenciado.
2. Preencher valores em `docs/tormenta/tabelas/*.json` (formato em [tabelas/README.md](tabelas/README.md)) — não commitar conteúdo protegido se a política do repositório não permitir; em caso de dúvida, manter só estrutura vazia e carregar dados em ambiente privado.
3. Implementar motor de regras ou seeds a partir dos JSONs, com testes unitários.
