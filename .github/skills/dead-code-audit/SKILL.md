---
name: dead-code-audit
description: Detecta funções e métodos definidos sem uso aparente no backend Python e no frontend JavaScript. Use when the user asks for unused functions, dead code, métodos sem uso, or código morto.
---

# Auditoria de código morto

Espelho da skill canónica em `.cursor/skills/dead-code-audit/SKILL.md`.

```bash
python3 scripts/detectar_codigo_morto.py
python3 scripts/detectar_codigo_morto.py --prefix backend/app/games/tormenta
```

Trate a saída como candidatos. Confirme com busca no código. Não apague nada sem pedido explícito.
