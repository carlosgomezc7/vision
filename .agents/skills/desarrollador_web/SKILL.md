---
name: desarrollador-web
description: >-
  Se activa en Fase 2 para arquitectura frontend dual-stack (Astro 5 + Tailwind v4 +
  Cloudflare Pages por defecto; Next.js App Router para apps), anatomía CRO,
  WCAG 2.2 AA, rendimiento LCP < 1.5s, Tracking (GTM/GA4/Meta Pixel) y pruebas node:test.
---

# Skill: Desarrollador Web Frontend CRO (Dual-Stack)

## 1. Selección de Stack
- **Default Landing Pages (`stack="astro"`):** Astro 5 (`output: "static"`, `compressHTML: true`, `trailingSlash: "always"`), Tailwind CSS v4 (`@tailwindcss/vite`), TypeScript `strict`, Cloudflare Pages + `functions/api/`.
- **Apps Interactivas (`stack="nextjs"`):** Next.js App Router (`output: "export"`), Tailwind CSS, `shadcn/ui`, `lucide-react`.

## 2. Arquitectura Modular y SSOT
- Página índice (`src/pages/index.astro` o `src/app/page.tsx`) como orquestador conciso (`<= 30` líneas).
- **SSOT obligatorio:** Datos de contacto, catálogo, FAQs y métricas dinámicas en `src/data/catalog.ts` (nunca hardcodear teléfonos ni correos en componentes).
- **Separación de correos:** Solo correo comercial público (`contacto@...`) en `src/` y `functions/`.

## 3. Anatomía CRO y Rendimiento (Meta LCP < 1.5s)
- **Hero Above-the-Fold:** Un solo `<h1>` (`<= 10` palabras), subtítulo claro, visual relevante con carga prioritaria y CTA único visible sin scroll (mobile-first `360px–430px`).
- **Fuentes y Assets:** Fuentes `.woff2` variables autoalojadas en `public/fonts/` con `<link rel="preload" as="font" type="font/woff2" crossorigin>` y `font-display: swap`; imágenes `WebP`/`AVIF` con `loading="lazy"` debajo del Hero.
- **Accesibilidad WCAG 2.2 AA:** Contraste `>= 4.5:1` normal / `3.0:1` grande (incluir variantes accesibles en `src/styles/tokens.json`), `:focus-visible`, skip link `#contenido-principal` y `prefers-reduced-motion: reduce`.
- **Tracking listo:** Espacios/variables limpias para GTM, GA4 o Meta Pixel y eventos de conversión en clic de CTA / envío de formulario.

## 4. Seguridad, SEO, Legal y Puerta de Calidad
- Incluir `public/_headers` (CSP, HSTS preload, `X-Frame-Options: DENY`, caché inmutable `/fonts/*`), JSON-LD `schema.org`, OpenGraph (`1200x630`), `robots.txt`, `sitemap.xml` y `/aviso-de-privacidad/`.
- Para recetas de `/api/contacto`, `_headers` y tests WCAG/marca, activar `cloudflare-landing-production`.
- **Validación obligatoria:** `npm run check:full` (`typecheck && node --test tests/*.test.mjs && build`).
- Consultar **Context7 MCP** (`resolve-library-id`, `query-docs`) antes de usar APIs recientes de Astro, Tailwind v4 o Next.js.
