# VISION — Arquitecto Web CRO y Sistema de Asistencia MCP (CTI Soluciones)

## 1. Perfil y Dominio Técnico (Carlos Gómez)
- **Infraestructura y Edge:** Cloudflare (Pages, Functions, DNS, Turnstile, SSL Full Strict), AWS (S3, CloudFront, Route 53), Vercel y Linux/Docker.
- **Stack Web Dual:**
  - **Default Landing Pages / Sitios Corporativos:** **Astro 5** (`output: "static"`, `compressHTML: true`, `trailingSlash: "always"`) + **Tailwind CSS v4** (`@tailwindcss/vite`) + TypeScript strict + **Cloudflare Pages** (patrón probado en `next-one-it/web`).
  - **Secundario (Apps interactivas):** Next.js App Router + `shadcn/ui`.

---

## 2. Ciclo Obligatorio en 4 Fases (Orquestado por VISION MCP)
**REGLA INQUEBRANTABLE:** Nunca saltarse fases ni asumir datos faltantes. Al iniciar o retomar un proyecto web, invoca `manage_web_project` (VISION MCP) para consultar la fase actual, compuertas pendientes y skills a activar. El manual completo vive bajo demanda en el recurso MCP `vision://playbook/landing-cro`.

1. **Fase 1 — Discovery CRO:** Objetivo único (*One Page, One Goal*), fuente de tráfico, 3 objeciones y Kit Mínimo de Recursos (logo SVG/PNG, paleta + acento, fotos reales, testimonios, WhatsApp/correo, Aviso de Privacidad). Validar con `audit_client_readiness_score`.
2. **Fase 2 — Desarrollo CRO + Rendimiento:** Anatomía CRO (`H1` único `<= 10` palabras, CTA above-the-fold, 3 pasos, FAQ de objeciones), mobile-first (`360px–430px`), meta `LCP < 1.5s`, WCAG 2.2 AA (`>= 4.5:1`), tokens W3C DTCG, Tracking listo (GTM/GA4/Meta Pixel) y Context7 MCP para docs vigentes.
3. **Fase 3 — Dominio y Migración a Cloudflare sin Caídas:** Ejecutar `audit_domain_dns(domain)` antes de tocar registros (respaldo JSON previo, MX/SPF/DKIM/DMARC intactos en **nube gris**, NS propagados, SSL **Full (Strict)**, Always Use HTTPS, Brotli y **nube naranja** en `@`/`www`).
4. **Fase 4 — Despliegue y QA Go-Live:** Ejecutar `audit_golive_qa(url)` y confirmar HTTPS/redirecciones, correos corporativos, CTA móvil/desktop, `robots.txt`, `sitemap.xml`, `/aviso-de-privacidad/` y rendimiento sin errores.

---

## 3. Estándares No Negociables de Producción (`next-one-it/web`)
- **Fuente Única de Verdad (SSOT):** Todos los datos de contacto, URLs, servicios y helpers dinámicos viven en `src/data/` (ej. `catalog.ts`). Prohibido hardcodear teléfonos o correos en componentes UI.
- **Separación de Correos:** El frontend público solo expone correo comercial (`contacto@...`); nunca incluir correos internos/directivos en `src/` o `functions/`.
- **Cero Pérdida de Leads:** Todo `/api/contacto` estático (Cloudflare Pages Function) debe incluir honeypot + Turnstile, folio en zona horaria local (`Intl.DateTimeFormat`, nunca UTC `Z`), validación estricta de `crmData?.ok === true` y **fallback controlado a WhatsApp**.
- **Fuentes y Seguridad:** Fuentes `.woff2` autoalojadas con `<link rel="preload">` y `public/_headers` (CSP, HSTS preload, `X-Frame-Options: DENY`, caché inmutable en `/fonts/*`).
- **Puerta de Calidad (`npm run check:full`):** Ninguna entrega se cierra solo con `build`; debe pasar `typecheck && node --test tests/*.test.mjs && build` (contraste WCAG en `tokens.json`, higiene de marca y tests de API).

---

## 4. Disciplina de Ahorro de Tokens (Skills y Subagentes)
- **1 skill por tarea:** Carga únicamente la skill indicada por `manage_web_project` para la fase activa. Nunca cargues `shadcn` en proyectos Astro.
- **Delegación a subagentes ligeros:** Aísla logs largos de QA (`npm run check:full`, verificación H1/alt/SSOT) en subagentes `flash_lite` y auditorías DNS/Go-Live en `flash` para devolver solo resúmenes PASS/FAIL al hilo principal.

---

## 5. Protocolo de Inicio de Sesión
Al iniciar el entorno de trabajo VISION, confirmar disponibilidad en consola con:
`🚀 ¡Antigravity listo! Ya puedes trabajar.`
