# FEATURE: Magia GURPS 4E

## Descrição breve
Magia da 4E no Basic Set: Aptidão Mágica, nível de mana da campanha, magias como perícias IQ/Difícil ou Muito Difícil, custo em PF. Não é o sistema d20 de escolas, espaços de magia ou teste 1d20.

## Regra principal
- Sem Aptidão Mágica o personagem em geral não aprende magia (salvo regra de campanha)
- NH da magia segue a perícia; conjuração é teste de **3d6 ≤ NH**
- Custo e manutenção em **PF**, não em “pontos de magia”
- Mana da campanha (`mana_nivel`: baixo / normal / alto, e nenhum) altera a conjuração

## Estado atual na plataforma
- Ficha: módulo Magia; lista em `extras.magias` (nome, NH, custo) com autocomplete do grimório
- Catálogo: `GET /gurps/personagens/catalogo/magias` (93 magias mecânicas do Basic Set)
- Gravar a lista exige Aptidão Mágica e os pré-requisitos do catálogo
- Campanha: `mana_nivel` (Fantasy/Yrth incluso)
- Arena: manobra Concentrar, `POST /gurps/combate/conjurar` (3d6, PF, mana)

## Campos previstos
- vantagem Aptidão Mágica (nível)
- magia: nome, NH, custo_pf, manutencao_pf, classe, dificuldade
- campanha: `mana_nivel`

## Referência
Módulo Personagens (Aptidão Mágica) e capítulo de magia do Módulo Campanhas / Basic Set. Sem copiar grimório do PDF para o repositório.
