# Contrato de dados — `ficha_json`, API e retrato

## Colunas SQL (`tormenta_personagens`)

| Coluna | Uso |
|--------|-----|
| Atributos `*_valor` | FOR, DES, CON, INT, SAB, CAR — **v1.3:** valor nativo de jogo (−2…+4 na criação típica; monstros ex.: For 5). **MB:** score 8–18 |
| `pv_max`, `pv_atual` | Pontos de vida |
| `pa_max`, `pa_atual` | Pontos de Magia (PM na UI; colunas `pa_*` no banco) |
| `ca`, `rd`, `nivel`, `iniciativa`, `deslocamento`, `tamanho` | Combate / exploracao |
| `fort_total`, `ref_total`, `von_total` | Resistências totais na ficha |
| `ficha_json` | Ver secção abaixo |
| `foto_url` | URL HTTPS do retrato (Cloudinary em produção, relativo `/uploads/...` em dev) — **nullable** |

## `ficha_json` — chaves usadas pelo frontend atual

Documentado também em `backend/app/games/tormenta/README.md`. Resumo:

- `origem`, `pericias[]`, `ataques[]`, `equipamentos[]`
- `pericias_usos_bonus` — mapa `{ [slug_pericia]: { [uso_id]: number } }` (ex.: `{ enganacao: { mentir: 2 } }`); bônus específico do uso na rolagem (RF-T04i); zeros omitidos; ids canônicos Cap. 2 v1.3 (migração de legados no cliente)
- Catálogo de referência (não aplicado automaticamente): `backend/app/games/tormenta/data/bonus_pericias_fontes_v13.json` (RF-T14) — itens/poderes/raça com +/− em perícias
- `oficio_especialidades[]` — especialidades de Ofício (v1.3); cada uma vira linha própria na tabela
- `defesa_detalhe`, `armadura_escudo_tabela`
- `talentos_texto`, `magias_texto`, `raca_origem_texto`
- `raca_tormenta_slug`, `raca_tormenta_mais2a`, `raca_tormenta_mais2b`, `raca_tormenta_livre` (raça MB + escolhas Humano/Lefou ou texto livre)
- `atributos_compra` — mapa `{ for, des, con, int, sab, car }` com **valores-base na geração** (v1.3: −2…+4 + Tabela 1-1; MB: 8–18 + 20 pts)
- `regra_versao` — `v13` (Edição Jogo do Ano) ou `mb` (legado)
- `dinheiro`, `carga`, `idiomas`, `campanha`, `mestre`, `outros_jogadores`, `xp_atual`, `xp_proximo`
- `reliquias[]` — itens mágicos HA (nome, efeito_resumo, slug opcional); área **Relíquias** na ficha, separada do inventário mundano
- `armaduras_protecao[]` — proteção equipada (CA); efeitos estruturados em catálogo HA quando aplicável
- `historia`, `personalidade`, `aparencia`, `notas`
- **Grimório / conjuração MB:** `tormenta_classe_mb_slug`, `tormenta_conjuracao_manual_mb`, `tormenta_nivel_conjurador_mb` (opcional), `tormenta_niveis_classe_mb` (opcional, lista `{slug, nivel}` — editável na ficha em «Multiclasse — classes conjuradoras» ou no JSON), `tormenta_grimorio_sessao_mb` (`pm_gastos_sessao`, `preparadas_anotacao` — lembretes de sessão)
- **Ameaça (NPC/monstro):** `ameaca` — objeto com `nd` (float; fracionários `0.25`/`0.5`; pode ser `null` com `nd_rotulo` `S`/`S+`/`?`), `nd_rotulo` opcional, `papel_combate` (`solo`|`lacaio`|`especial`), `tipo_criatura`, `percepcao`, `sentidos`, `atributos_nulos[]`, `pericias_fortes[]`, `pericias_fracas_bonus`, `acoes` (`corpo_a_corpo`|`distancia`|`especiais`|`magias`), `equipamento_tesouro`, `texto_override`. Legado do bestiário: `nd` / `tipo_criatura` / `bestiario_slug` / `bestiario_fonte` (`t20_v13` | `dda_v11`) na raiz do JSON. Catálogo unificado: `bestiario_v13.json` + `bestiario_dda_v11.json` via `GET /tormenta/regras/bestiario`. Ver `.cursor/requisitos/tormenta/13-construcao-npc-monstro.md` e RF-T12g.
- **API Ameaça:** `GET /api/v1/tormenta/personagens/{id}/bloco-ameaca`; `POST /api/v1/tormenta/personagens/{id}/converter-ameaca`.
- **Ferimentos v1.3:** `ficha_json.ferimentos_v13` — `{ sangrando, estavel, morto }`. `pv_atual` pode ficar negativo. Descanso: `POST .../descanso`. Sangramento: `POST .../ferimentos/sangramento`. Estabilizar: `POST .../ferimentos/estabilizar`.
- **Distinção HA-5:** `ficha_json.distincao` — `{ slug, admissao_concluida, poderes_adquiridos[], nome_anterior? }`. Catálogo: `GET /tormenta/regras/distincoes`. Exige `game_suplemento=herois_arton`.

Novas chaves devem ser **aditivas** (nunca remover silenciosamente) para compatibilidade com fichas já salvas.

**Compra por pontos (jogador):** v1.3 — bases −2…+4, soma dos custos = **10** pts (Tabela 1-1). MB — bases 8–18, soma = **20** pts. Monstro/NPC: sem essa regra; `*_valor` = atributo nativo livre.

**Escala 6–18 (Tabela 1-1):** usada **somente** na conversão 4d6 durante a criação — **não** persistir nem exibir na ficha pronta v1.3.

### Evolução recomendada

1. **IDs de catálogo** em arrays paralelos (`poder_ids: number[]`) quando catálogos SQL existirem.
2. **Versão de schema** opcional: `ficha_json._schema_version: 1` para migrações automáticas futuras.

## API

- `POST /api/v1/tormenta/regras/pericias/calcular-bonus` (e lote) — `outros` (linha) + `bonus_uso` (uso manual) + opcional `itens_com_melhorias` / `uso_id` (RF-T14: agrega mods TS). Response: `bonus_itens`, `itens_fontes`, `bonus_uso` total.
- `POST /api/v1/tormenta/regras/efeitos/agregar` — agrega bônus/penalidades de origem, poderes e itens (`ficha_json`, `poderes_slugs`, `contexto`). Response: `fontes`, `totais`, `condicionais`, `ativos`.
- `GET /api/v1/tormenta/regras/origens?suplemento=herois_arton` — inclui as 30 origens HA. As origens HA vêm com `beneficio_fixo: true`: o benefício é **único e automático** (livro, p. 46), não há "escolha 2". Todas as perícias de `beneficios_pericias` são treinadas automaticamente e concedem vaga extra no orçamento. `poderes_escolher` (ex.: Menestrel = 1) indica quantos poderes de `beneficios_poderes` o jogador escolhe; quando ausente, todos são automáticos. O backend completa `ficha_json.origem_beneficios` com os benefícios automáticos, então o cliente só precisa enviar a escolha opcional de poder.
- `POST /api/v1/tormenta/personagens/{id}/habilidades-origem/ativar` — ativa uma habilidade acionável da origem. Payload: `{ "habilidade_id": "..." }`. O servidor confere se a habilidade pertence à origem atualmente salva, usa o custo de PM do catálogo (o cliente não pode sobrescrevê-lo), rejeita saldo insuficiente e devolve `pa_atual_antes`, `pa_atual_depois`, `pa_max`, frequência, duração e resumo. Na ficha, usos `1×/cena` e efeitos com duração de cena ficam marcados localmente até o usuário acionar **Nova cena**; PM é sempre persistido pelo backend.
- `GET /api/v1/tormenta/regras/reliquias` — catálogo de itens mágicos HA (Cap. 3).
- `GET /api/v1/tormenta/regras/equipamentos?suplemento=herois_arton` — inclui arsenal HA.
- `POST/PATCH` aceitam `foto_url` como string opcional (comprimento máximo definido no schema Pydantic).
- Validação de URL pode ser fase posterior (formato básico ou allowlist de domínio).
- `GET /api/v1/tormenta/regras/atributos` — resposta `{ pontos_compra_iniciais, custos[], pericias[] }` (`pericias[].nome`, `atributo`, `somente_treinado`, `penalidade_armadura`). Espelha `data/atributos_compra_pontos.json` + `data/pericias_atributo_chave.json`. Fallback estático na ficha: `/games/tormenta/data/regras-atributos.json`.
- `GET /api/v1/tormenta/regras/racas` — raças MB (`slug`, `nome`, `ajustes`, `escolhe_duas_mais2`, `mod_car_fixo`, `tracos_resumo`, `idioma_racial_mb`), mais `idiomas_geral_mb` e `idiomas_tabela_mb` (tabela do livro). Fallback estático: `/games/tormenta/data/racas-mb.json`.
- `GET /api/v1/tormenta/regras/magias` — catálogo MB de magias (`q`, `circulo`, `tipo`, `escola`, paginação). Com `catalogo_por_classe_mb=true`, `classe_mb_slug` e `nivel_mb`, restringe ao **tipo de lista** (arcana/divina) e ao **círculo máximo** lançável naquele nível (MB; ver `magias_progressao_mb_t20.py`). Use `conjuracao_manual_mb=true` para ignorar essa restrição (multiclasse / mesa). Ver `docs/tormenta/grimorio-mb-mesa.md`.
- `GET /api/v1/tormenta/regras/conjuracao-preview` — CD base (10+mod), modificador da chave e PM máx. de conjuração MB (`classe_slug`, `nivel`, opcional `nivel_conjurador`, `for_valor`…`car_valor`). Inclui `magias_lista_tipo` e `magias_circulo_max` para alinhar o catálogo ao nível da classe.
- **Upload de ficheiro** (em vez de URL): reutilizar o padrão do hub D&D (`FileService` + Cloudinary) num endpoint dedicado Tormenta é trabalho futuro; até lá, URL absoluta ou caminho `/uploads/...` em dev.
