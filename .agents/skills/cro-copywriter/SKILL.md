---
name: cro-copywriter
description: >-
  Use in Phase 2a to write high-converting Landing Page copy in a single pass
  directly into src/data/catalog.ts (H1 <= 10 words, single CTA, 3-step process,
  and 3-objection FAQ), avoiding multi-turn copy rewrites and saving tokens.
---

# Skill: CRO Copywriter (1 Pasada → `src/data/catalog.ts`)

Transforma el brief de Fase 1 en copy listo para producción en **una sola pasada**, estructurado directamente para el SSOT `src/data/catalog.ts`:

## Reglas CRO Estrictas
1. **One Page, One Goal:** Todo el copy empuja hacia el mismo CTA principal (WhatsApp, formulario, agenda o compra). Cero mensajes dispersos.
2. **Hero Above-the-Fold:**
   - `H1`: **máximo 10 palabras**, orientado a resultado concreto para el cliente (sin jerga técnica vacía).
   - Subtítulo: 1–2 líneas explicando cómo lo logra y para quién.
   - CTA principal: verbo de acción + beneficio (ej. *"Solicitar diagnóstico por WhatsApp"*).
3. **Bloques de Persuasión en Orden:**
   - **Prueba social inmediata:** años de trayectoria dinámicos (`experience.ts`), clientes atendidos o garantías verificables.
   - **Beneficios escaneables:** tarjetas cortas (título + 1 línea + entregable tangible).
   - **Proceso en 3 pasos:** Paso 1 → Paso 2 → Paso 3 eliminando fricción.
   - **Testimonios reales:** nombre, rol/empresa y resultado concreto.
   - **FAQ anti-objeciones:** responde directamente las **3 objeciones principales** capturadas en Fase 1.
   - **CTA final + Footer minimalista:** refuerzo del mismo CTA y enlace a `/aviso-de-privacidad/`.

## Salida Esperada (Ahorro de Tokens)
Escribe el copy directamente en las constantes tipadas de `src/data/catalog.ts` (`CONTACT_INFO`, `HERO_COPY`, `BENEFITS`, `PROCESS_STEPS`, `TESTIMONIALS`, `FAQ_ITEMS`) sin generar borradores redundantes en el chat.
