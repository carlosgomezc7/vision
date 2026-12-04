# Hosting, Cloudflare Pages & Deployment Strategies

Primary production target for VISION Landing Pages is **Cloudflare Pages + Cloudflare DNS**:

1. **Cloudflare Pages (Recommended Default):**
   - Automatic CI/CD from Git (`npm run build` -> `dist`) or `wrangler pages deploy`.
   - Zero-cost serverless edge endpoints under `functions/api/*` (ideal for `/api/contacto` lead capture).
   - Declarative security and immutable cache rules via `public/_headers`.
   - Native SSL/TLS Full (Strict), Always Use HTTPS, Brotli, and Cloudflare Turnstile anti-spam.
2. **Secondary Targets (when required by client):**
   - Vercel (Next.js apps), AWS S3 + CloudFront, or custom VPS/containers behind Cloudflare proxy.
