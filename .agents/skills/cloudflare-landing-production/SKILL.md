---
name: cloudflare-landing-production
description: >-
  Use in Phases 2, 3, and 4 when implementing Cloudflare Pages production hardening
  learned from next-one-it/web: /api/contacto Edge Function (honeypot, Turnstile,
  local timezone folio, WhatsApp fallback), public/_headers, zero-dependency node:test
  WCAG/brand-hygiene suites, and Cloudflare DNS/Go-Live commands.
---

# Skill: Producción Cloudflare Pages (Patrón `next-one-it/web`)

Recetas probadas en producción bajo *Progressive Disclosure*. Lee el archivo de `references/` **únicamente** cuando vayas a generar ese artefacto exacto:

1. **Endpoint de Leads sin pérdida (`functions/api/contacto.ts`):**
   - Progressive enhancement (`application/json` + `FormData` 303), honeypot (`website_url`), Cloudflare Turnstile, folio en zona horaria local (`Intl.DateTimeFormat`, evitando `hour === "24"` y UTC `Z`), validación estricta de `crmData?.ok === true` (Apps Script responde HTTP 200 aun con error) y fallback automático a `https://wa.me/...`.
   - Receta completa: [contacto-function.md](./references/contacto-function.md)
2. **Cabeceras de Seguridad y Caché Inmutable (`public/_headers`):**
   - CSP (con Turnstile y `form-action 'self' https://wa.me`), HSTS preload, `X-Frame-Options: DENY`, `Permissions-Policy`, caché inmutable en `/fonts/*` y `/_astro/*`.
   - Plantilla lista: [headers-template.md](./references/headers-template.md)
3. **Suite de Pruebas Sin Dependencias (`node --test tests/*.test.mjs`):**
   - Contraste WCAG 2.2 AA (`>= 4.5:1`) sobre `src/styles/tokens.json`, `index.astro <= 30` líneas, cero correos internos ni teléfonos hardcodeados en componentes, y mocks de `onRequestPost` (DST, medianoche, fallback WhatsApp).
   - Plantilla lista: [node-test-wcag.md](./references/node-test-wcag.md)

## Comandos Estándar de Validación y Despliegue
```bash
# Puerta de calidad obligatoria antes de Fase 3
npm run check:full   # astro check && node --test tests/*.test.mjs && astro build

# Despliegue manual con Wrangler (si no hay CI Git automático)
npx wrangler pages deploy dist --project-name=<proyecto> --branch=main
```

## Verificación en Fase 3 y Fase 4 (VISION MCP)
- **Fase 3 (DNS sin caídas):** Ejecutar `audit_domain_dns(domain)` para respaldo JSON previo y confirmar MX/SPF/DKIM/DMARC en **nube gris** antes de cambiar Nameservers.
- **Fase 4 (Go-Live):** Ejecutar `audit_golive_qa(url)` y confirmar HTTPS, redirecciones, `robots.txt`, `sitemap.xml`, `/aviso-de-privacidad/` y CTA móvil/desktop.
