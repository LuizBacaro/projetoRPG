---
name: dead-code-audit
description: >-
  Detecta funções e métodos definidos no código e sem uso aparente (código morto)
  no backend Python e no frontend JavaScript do Arena. Use when the user asks to
  find unused functions, dead code, métodos sem uso, código morto, or to audit
  leftover helpers after a refactor.
---

# Auditoria de código morto

## Quando usar

Pedido de funções/métodos sem uso, limpeza após refactor, ou revisão de código morto.

## Como executar

Na raiz do repositório:

```bash
python3 scripts/detectar_codigo_morto.py
python3 scripts/detectar_codigo_morto.py --prefix backend/app/games/tormenta
python3 scripts/detectar_codigo_morto.py --lang python --json
```

O script é heurístico. Trate a saída como **candidatos**, não como lista para apagar.

## Fluxo

1. Rodar o script (repo inteiro ou `--prefix` da área pedida).
2. Para cada candidato, confirmar uso real:
   - Python: `getattr`, strings de nome, entrypoints FastAPI/Pydantic já filtrados, reexports.
   - JS: `window.foo`, handlers em HTML (`onclick`, `addEventListener`), nomes montados em string.
3. Classificar: **morto confirmado**, **falso positivo**, **incerto**.
4. Não remover código sem pedido explícito do usuário.
5. Relatório em português, agrupado por ficheiro.

## Relatório

```markdown
# Código morto — [escopo]

## Confirmado
- `ficheiro:linha` `nome` — por que não há uso

## Falsos positivos
- `ficheiro:linha` `nome` — onde é chamado

## Incerto
- `ficheiro:linha` `nome` — o que falta verificar
```

## Limites

- Não analisa CSS nem SQL.
- Métodos com o mesmo nome em classes diferentes podem mascarar um morto.
- Funções só usadas em testes aparecem como usadas (os testes entram na varredura).
