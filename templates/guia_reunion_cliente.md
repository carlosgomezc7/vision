# 🎯 Guía de Escucha al Cliente — VISION MCP (4 Fases CRO)
*CTI Soluciones — Carlos Gómez*

Esta guía está diseñada para que en tus reuniones con clientes te enfoques en **escuchar el negocio y capturar el brief CRO mínimo** sin saltarte fases. Cada dato alimenta directamente la máquina de estados `manage_web_project` de **VISION MCP**.

---

## 🗺️ Matriz: Qué Escuchar del Cliente (Fase 1 Discovery CRO)

| # | Qué preguntarle / escuchar | Qué valida tu oído | Campo en JSON | Herramienta VISION |
|---|---|---|---|---|
| **1** | *"¿Cuál es el objetivo único de esta página (WhatsApp, formulario, agenda o compra)?"* | **One Page, One Goal** (1 CTA principal). | `objetivo_principal_landing`, `llamado_a_la_accion_cta` | `manage_web_project`, `create_landing_page_specification` |
| **2** | *"¿De dónde vendrá el tráfico y cuáles son las 3 dudas más comunes de tus prospectos?"* | Tráfico (Meta/Google Ads/orgánico) + 3 objeciones para FAQ. | `fuente_trafico`, `objeciones_principales` | `audit_client_readiness_score`, `cro-copywriter` |
| **3** | *"¿Qué sitios admiras y qué colores representan tu marca (primario + acento)?"* | Dirección estética, paleta y restricciones. | `paleta_de_colores`, `adjetivos_estilo_visual` | `generate_design_tokens_w3c`, `audit_theme_palette` |
| **4** | *"¿Tienes listos logo SVG/PNG, fotos reales, testimonios, WhatsApp/correo y Aviso de Privacidad?"* | **Kit Mínimo de Recursos** (bloquea Fase 2 si falta algo crítico). | `kit_recursos`, `tiene_logotipo`, `canales_de_contacto` | `audit_client_readiness_score`, `manage_web_project` |
| **5** | *"¿Ya cuentas con dominio propio y correos corporativos activos?"* | Define **Caso A** (sin dominio) o **Caso B** (migración Cloudflare sin caídas). | `dominio` | `audit_domain_dns` (Fase 3) |

---

## ⚡ Ciclo Completo en 4 Fases con VISION MCP

1. **Fase 1 — Discovery CRO:** `manage_web_project(action="start", ...)` + `audit_client_readiness_score(payload)` → si faltan recursos, genera checklist para el cliente antes de avanzar.
2. **Fase 2 — Desarrollo CRO + Rendimiento:** Tokens WCAG AA (`>= 4.5:1`), `create_landing_page_specification(stack="astro")` (Astro 5 + Tailwind v4 + Cloudflare Pages por defecto; Next.js solo para apps), `H1 <= 10 palabras`, `LCP < 1.5s`, Tracking (GTM/GA4/Meta Pixel), `public/_headers`, `functions/api/contacto.ts` y `npm run check:full`.
3. **Fase 3 — Dominio y Cloudflare:** `audit_domain_dns(domain)` (respaldo JSON previo, MX/SPF/DKIM/DMARC en nube gris, NS de Cloudflare, SSL Full Strict + Always Use HTTPS + Brotli).
4. **Fase 4 — Despliegue y QA Go-Live:** `audit_golive_qa(url)` (HTTPS, redirecciones, `robots.txt`, `sitemap.xml`, `/aviso-de-privacidad/`, correos y CTA móvil/desktop) + `log_retrospective`.
