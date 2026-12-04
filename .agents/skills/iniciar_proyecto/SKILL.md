---
name: iniciar-proyecto
description: >-
  Se activa cuando el usuario pide iniciar o crear una Landing Page o sitio web
  ("iniciemos un proyecto", "nuevo proyecto", "crear landing page", "start a project").
  Orquesta el ciclo completo de 4 Fases con VISION MCP sin saltarse etapas.
---

# Skill: Iniciar Proyecto Web con VISION MCP (4 Fases CRO)

Cuando el usuario quiera arrancar un sitio web o Landing Page, sigue este flujo estricto y reporta siempre en qué **Fase (1–4)** estamos:

## Paso 0: Registrar Estado en VISION MCP
Invoca inmediatamente:
```text
manage_web_project(action="start", client_name="<Cliente>", domain="<dominio si existe>", stack="astro")
```
(Usa `stack="nextjs"` solo si el proyecto requiere app interactiva en React.)

## Fase 1: Discovery CRO (No saltar)
1. Activa la skill `web-discovery` o usa `get_client_listening_guide`.
2. Valida 1 CTA único (*One Page, One Goal*), fuente de tráfico, 3 objeciones y Kit Mínimo de Recursos (logo SVG/PNG, colores, fotos reales, testimonios, contacto, Aviso de Privacidad).
3. Ejecuta `audit_client_readiness_score(payload)` e `ingest_client_discovery(payload)`. Si faltan recursos, entrega checklist al cliente antes de programar.
4. Marca compuertas con `manage_web_project(action="update", ...)` y avanza con `action="advance"`.

## Fase 2: Diseño y Desarrollo Dual-Stack
1. Activa `cro-copywriter` (copy en 1 pasada → `src/data/catalog.ts`), `diseno_ux_consultor` + `ui-ux-pro-max` (paleta WCAG 2.2 AA y dirección visual) y `desarrollador_web` + `cloudflare-landing-production`.
2. Genera tokens (`generate_design_tokens_w3c`, `audit_theme_palette`) y especificación (`create_landing_page_specification`).
3. Inicializa el repositorio:
   - **Opción A (Default Landing Page — Astro 5 + Tailwind v4 + Cloudflare Pages):**
     `npm create astro@latest ./ -- --template minimal --typescript strict --install --no-git` + `npm i -D @tailwindcss/vite tailwindcss` + `src/data/catalog.ts`, `src/styles/tokens.json`, `public/_headers`, `functions/api/contacto.ts`, `tests/*.test.mjs`.
   - **Opción B (Apps interactivas — Next.js):**
     `npx -y create-next-app@latest ./ --typescript --tailwind --eslint --app --src-dir --import-alias "@/*" --use-npm --yes` + `npx -y shadcn@latest init --yes --defaults --force`.
4. Ejecuta `npm run check:full` (`typecheck && node --test && build`) y avanza a Fase 3 con `manage_web_project(action="advance")`.

## Fase 3: Dominio y Cloudflare sin Caídas
1. Invoca `audit_domain_dns(domain)` (respaldo JSON previo, MX/SPF/DKIM/DMARC en nube gris, SSL Full Strict, Always Use HTTPS, Brotli).
2. Usa el MCP `cloudflare` si aplica y avanza a Fase 4 con `manage_web_project(action="advance")`.

## Fase 4: Despliegue y QA Go-Live
1. Despliega en Cloudflare Pages y ejecuta `audit_golive_qa(url)`.
2. Valida HTTPS/redirecciones, correos, CTA móvil/desktop, `robots.txt`, `sitemap.xml`, `/aviso-de-privacidad/` y rendimiento (`LCP < 1.5s`).
3. Registra aprendizajes con `log_retrospective` y cierra con `manage_web_project(action="advance")`.
