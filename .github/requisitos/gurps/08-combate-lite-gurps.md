# FEATURE: Combate Lite GURPS 4E

## Descrição breve
Arena GURPS com turno de 1 segundo, ordem por Velocidade básica, manobra, ataque 3d6, defesa ativa e dano com RD.

## Regra principal
- Ordem: Velocidade básica decrescente, depois DX, depois aleatório (`ordenar_personagens_para_turno_gurps`)
- Ataque: **3d6 ≤ NH** da arma/perícia
- Defesa ativa: Esquiva, Aparar ou Bloqueio
- Dano: expressão `Nd+bônus`; RD reduz o dano; PV atuais caem
- Não usar iniciativa `1d6 + mod`, ataque `1d20 + perícia` nem CA / defesa passiva 10+DEX

## Estado atual
- Ordem por VB
- Manobra e postura no turno
- Ataque → defesa → dano
- Gasto de PF em esforço
- RD de armadura

## Ainda aberto
- Conjuração na arena
- Condições avançadas além do recorte Lite já entregue

## Referência
Módulo Básico Lite, combate. Decisão G0.1 no roadmap GURPS.
