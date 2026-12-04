# Receta: `functions/api/contacto.ts` (Cloudflare Pages Function)

## Reglas Clave
1. **Dual parser:** soporta `application/json` (JS) y `FormData` (sin JS → redirect HTTP 303).
2. **Honeypot silencioso:** si el campo oculto `website_url` viene lleno, responde 200 `{ ok: true, delivered: "ignored" }` sin disparar webhook.
3. **Turnstile condicional:** valida contra `https://challenges.cloudflare.com/turnstile/v0/siteverify` cuando `env.TURNSTILE_SECRET_KEY` está configurado.
4. **Zona horaria local y folio determinista:** usa `Intl.DateTimeFormat` con `timeZone` del cliente (ej. `America/Tijuana` o `America/Mexico_City`), normalizando `hour === "24" ? "00"` y generando folio `PREFIJO-YYYYMMDD-XXXX` con la fecha local (nunca UTC `Z`).
5. **Validación estricta de Apps Script / CRM:** Google Apps Script devuelve HTTP 200 incluso en errores (`{ ok: false }`) o páginas HTML de login. Solo aceptar como entregado si `crmRes.ok && crmData?.ok === true`.
6. **Cero pérdida de leads:** ante cualquier fallo de red o respuesta sin `ok: true`, devolver `{ ok: true, delivered: "whatsapp_fallback", folio, whatsappFallbackUrl }` (o redirect 303 a `wa.me` en modo FormData).
7. **Separación de correos:** nunca exponer correos internos/directivos en el código público; el ruteo interno ocurre solo dentro del CRM/webhook.
