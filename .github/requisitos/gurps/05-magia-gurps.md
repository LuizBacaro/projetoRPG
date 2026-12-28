# FEATURE: Magia GURPS 4E

## Descrição breve
Magia da 4E no Basic Set: Aptidão Mágica, nível de mana da campanha, magias como perícias IQ/Difícil ou Muito Difícil, custo em PF. Não é o sistema d20 de escolas, espaços de magia ou teste 1d20.

## Regra principal
- Sem Aptidão Mágica o personagem em geral não aprende magia (salvo regra de campanha)
- NH da magia segue a perícia; conjuração é teste de **3d6 ≤ NH**
- Custo e manutenção em **PF**, não em “pontos de magia”
- Mana da campanha (`mana_nivel`: baixo / normal / alto, e nenhum) altera a conjuração

## Estado atual na plataforma
- Ficha: módulo Magia; lista em `extras.magias` (nome, NH, custo)
- Campanha: `mana_nivel` (Fantasy/Yrth incluso)
- Arena: ainda não resolve conjuração completa

## Próxima entrega (grimório)
- Catálogo de magias com custo, tempo, duração, classe e pré-requisitos mecânicos
- Validar Aptidão Mágica e pré-requisitos ao gravar a lista
- Na arena: manobra Concentrar, gasto de PF, teste 3d6

## Campos previstos
- vantagem Aptidão Mágica (nível)
- magia: nome, NH, custo_pf, manutencao_pf, classe, dificuldade
- campanha: `mana_nivel`

## Referência
Módulo Personagens (Aptidão Mágica) e capítulo de magia do Módulo Campanhas / Basic Set. Sem copiar grimório do PDF para o repositório.
