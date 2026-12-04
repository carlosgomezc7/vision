---
name: web-discovery
description: >-
  Se activa en Fase 1 (Discovery CRO) para entrevistar al cliente, validar el
  objetivo único (1 CTA), fuente de tráfico, 3 objeciones, Kit Mínimo de Recursos
  y generar un payload JSON validado para VISION MCP.
---

# Skill: Web Discovery — Fase 1 (Discovery CRO)

Conduce la entrevista modular de Fase 1 sin asumir datos faltantes y genera el payload JSON validado para `audit_client_readiness_score` e `ingest_client_discovery`.

## 0. Filtro de Seguridad Estricto (Inquebrantable)
PROHIBIDO capturar en texto plano contraseñas, claves privadas (SSL/SSH/GPG), API keys/tokens o datos bancarios. Si el cliente los ofrece, rechaza de inmediato, indica que irán en `.env` / Cloudflare Secrets y registra `"⚠️ Dato sensible ofrecido y rechazado correctamente"`.

## 1. Entrevista Modular (4 Bloques CRO)
Usa `ask_question` o diálogo estructurado para cubrir:

1. **Perfil de Negocio y CRO (`business_profile`):**
   - `company_name`, `business_sector`, `value_proposition`, `target_audience`
   - `primary_goal` (**One Page, One Goal**: 1 CTA único — WhatsApp, formulario, agenda o compra; rechaza menús distractores)
   - `traffic_source` (Meta Ads, Google Ads, orgánico)
   - `top_objections` (las 3 principales objeciones del cliente para el FAQ)
2. **Kit Mínimo de Recursos e Identidad (`branding_assets` + `resource_kit`):**
   - Logo (`SVG` o `PNG` sin fondo), colores de marca (primario + acento para CTA) y colores prohibidos.
   - Tipografías (y licencia web), adjetivos de estilo visual, sitios de referencia.
   - Fotografías reales del negocio/servicio, testimonios verificables, WhatsApp con mensaje prellenado o correo receptor y **Aviso de Privacidad**.
3. **Alcance Técnico (`technical_scope`):**
   - Secciones estimadas, integraciones (CRM/webhook, Turnstile, GTM/GA4/Meta Pixel), stack (`astro` default Landing Page o `nextjs` para app interactiva), proveedor de contenido.
4. **Infraestructura y Dominio (`infrastructure`):**
   - ¿Tiene dominio propio? (`domain_name` → define Caso A o Caso B en Fase 3), correos corporativos activos, hosting (`Cloudflare Pages` default), fecha objetivo, cumplimiento (`LFPDPPP`, `GDPR`).

## 2. Clasificación de Certeza y Validación
Cada campo clave lleva `certainty`: `"reported"` | `"supported"` | `"not_determined"` | `"conflict"`.
- Si faltan recursos críticos del Kit Mínimo, entrega un **checklist claro para el cliente** y NO avances a Fase 2.
- Antes de emitir el JSON final o el reporte Markdown, consulta solo cuando los necesites:
  - Esquema JSON estricto: [discovery_schema.json](./references/discovery_schema.json)
  - Plantilla de reporte final: [report_template.md](./references/report_template.md)

## 3. Cierre y Handoff en VISION MCP
1. Ejecuta `audit_client_readiness_score(payload)` e `ingest_client_discovery(payload)`.
2. Actualiza las compuertas de Fase 1 con `manage_web_project(action="update", ...)` y solicita `action="advance"` solo cuando el kit esté completo.
