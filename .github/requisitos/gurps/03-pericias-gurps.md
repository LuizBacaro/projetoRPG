# FEATURE: Perícias GURPS 4E

## Descrição breve
Perícias com NH, atributo base (ST/DX/IQ/HT/Vontade/Percepção), dificuldade (F/M/D/MD) e custo em pontos. A ficha lista o catálogo do Módulo Personagens (sumário) com fallback Lite.

## Regra principal
Teste de perícia: **3d6 ≤ NH efetivo**. NH padrão deriva do atributo base e dos pontos gastos, conforme a tabela de custo por dificuldade da 4E. Não usar 1d20.

## Campos da linha
- `nome`, `tipo` (ex.: `DX/M`), `nh`, `custo`

## Catálogo
- JSON: `backend/app/games/gurps/catalogs/gurps_personagens_sumario_catalogo.json` (lista de perícias)
- API: `GET /api/v1/gurps/personagens/catalogo/lite-ficha`
- Lite curto: `GET /api/v1/gurps/personagens/catalogo/pericias-lite`

## Pré-requisitos
- Lite: Medicina exige IQ ≥ 11 (`validar_pre_requisitos_lite`)
- Livro Personagens: perícias com pré-requisito de atributo, vantagem ou outra perícia — fase seguinte ao recorte Lite

## Custos (4E)
| Dificuldade | 1 ponto | 2 pontos | 4 pontos | cada +4 |
|-------------|---------|----------|----------|---------|
| Fácil | atributo | +1 | +2 | +1 |
| Média | atributo−1 | atributo | +1 | +1 |
| Difícil | atributo−2 | atributo−1 | atributo | +1 |
| Muito Difícil | atributo−3 | atributo−2 | atributo−1 | +1 |

## Referência
Módulo Personagens, Lista de Perícias. Sem copiar texto do PDF.
