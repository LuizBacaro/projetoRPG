# FEATURE: Equipamento GURPS 4E

## Descrição breve
Armas, armaduras e escudos da Lite/Personagens. Carga e RD entram na ficha e no combate. Não usar CA, bônus de defesa d20 nem carga `ST × 15 kg` de outros sistemas.

## Regra principal
- Armadura: RD subtrai do dano que passou
- Escudo: bônus de Bloqueio (DB) e RD quando aplicável
- Arma: dano GDP ou BAL derivado da ST, mais modificador da arma; NH da perícia
- Carga: níveis Nenhum/Leve/Médio/Pesado/Muito pesado alteram Deslocamento e Esquiva (Lite)

## Estado atual
- Catálogo Lite: `GET /api/v1/gurps/personagens/catalogo/equipamentos`
- Ficha: `extras.arma_item`, `extras.escudo_item`, armadura/RD
- Arena: RD da armadura no fluxo de dano

## Campos
- arma: nome, dano, tipo (GDP/BAL), alcance, NH
- armadura: nome, RD, local
- escudo: nome, DB, RD

## Referência
Módulo Básico Lite (combate e equipamento) e tabelas do Personagens quando a mesa pedir lista completa.
