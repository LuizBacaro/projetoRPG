# FEATURE: Atributos GURPS 4E

## Descrição breve
Os quatro atributos primários da ficha GURPS 4E: ST, DX, IQ e HT. Custos em pontos, derivados (PV, PF, Vontade, Percepção, Velocidade básica, Deslocamento, GDP/BAL, Esquiva).

## Regra principal
Testes usam **3d6**, sucesso se o total for **menor ou igual** ao nível efetivo. Atributo 10 é a média humana. Não usar modificador d20 (`atributo − 10`) como regra de teste.

## Campos
- `st_valor`, `dx_valor`, `iq_valor`, `ht_valor`
- custos: `st_custo`, `dx_custo`, `iq_custo`, `ht_custo`
- derivados: `pvs_valor`, `fadiga_valor`, `vontade_valor`, `percepcao_valor`, `velocidade_valor`, `deslocamento_valor`, `dano_impacto`, `dano_balanco`, `esquiva`

## Custos (construção por pontos)
Custo para alterar cada atributo em relação a 10 segue a tabela do Módulo Personagens / Lite (valores no catálogo `meta.custos_atributos`).

## Derivados (Lite, salvo modificador na ficha)
- PV máximo padrão = ST
- PF máximo padrão = HT
- Vontade padrão = IQ
- Percepção padrão = IQ
- Velocidade básica = (HT + DX) / 4, sem arredondar a fração
- Deslocamento básico = parte inteira da Velocidade básica
- Esquiva = parte inteira da Velocidade básica + 3
- Dano GDP/BAL pela tabela de ST

## Validações
- Recalcular derivados quando o atributo-fonte muda e o jogador não enviou override
- HT alimenta pré-requisitos de vantagens (ex.: Recuperação Acelerada exige HT 10+)

## Referência
Módulo Básico Lite e Módulo Básico Personagens, capítulo de atributos. Contrato de software: skill `gurps-4e-requisitos-ficha-arena`.
