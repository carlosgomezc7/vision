# Astro 5 + Cloudflare Pages Production Blueprint (`next-one-it/web`)

Battle-tested patterns absorbed from the `next-one-it/web` success case:

1. **Single Source of Truth (`src/data/catalog.ts`):** All contact info, phones, emails, services, FAQs, and dynamic helpers (`experience.ts`) live in `src/data/`. Components never hardcode contact strings.
2. **Public vs. Internal Email Separation:** Public frontend only exposes `contacto@...`; internal/executive emails (`direccion@...`) live exclusively in backend/CRM routing and are blocked by automated tests.
3. **Zero-Lead-Loss Edge Endpoint (`functions/api/contacto.ts`):**
   - Supports both `application/json` and native HTML `FormData` (303 redirect).
   - 2-layer anti-spam: hidden honeypot (`website_url` -> silent 200) + Cloudflare Turnstile `siteverify`.
   - Generates local-timezone folio (`PREFIX-YYYYMMDD-XXXX`) and ISO-8601 offset via `Intl.DateTimeFormat` (normalizing `hour === "24" ? "00"`, never UTC `Z`).
   - Validates BOTH `crmRes.ok` AND `crmData?.ok === true` (Apps Script returns HTTP 200 on errors). Any CRM failure degrades cleanly to a prefilled `https://wa.me/...` fallback URL.
4. **Hardened `public/_headers`:** Strict CSP (`font-src 'self'`, `form-action 'self' https://wa.me`, Turnstile), HSTS preload, `X-Frame-Options: DENY`, `Permissions-Policy`, and `max-age=31536000, immutable` on `/fonts/*` and `/_astro/*`.
5. **Automated Quality Gate (`npm run check:full`):** `astro check && node --test tests/*.test.mjs && astro build` verifying WCAG 2.2 AA contrast (`>= 4.5:1`) on `tokens.json`, `index.astro <= 30` lines, brand hygiene, and API fallback behavior.
