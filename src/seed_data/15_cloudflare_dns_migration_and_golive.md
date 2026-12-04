# Zero-Downtime Cloudflare DNS Migration & Go-Live QA (Phase 3 & 4)

## Phase 3: Domain & Cloudflare Migration
- **Case A (No domain):** Suggest short, clean `.com`/`.mx` names without hyphens or numbers. Register ALWAYS under the client's ownership with WHOIS privacy enabled.
- **Case B (Existing domain — Zero Downtime):**
  1. Run `audit_domain_dns(domain)` to audit and save a JSON backup of `A`, `AAAA`, `CNAME`, `NS`, `MX`, `TXT` (`SPF`, `DKIM`, `DMARC`).
  2. Add zone to Cloudflare and verify all `MX` and mail `TXT` records remain intact in **DNS Only (grey cloud)** mode. Never proxy mail records.
  3. Update the two Cloudflare Nameservers at the current registrar and verify propagation.
  4. Enable SSL/TLS **Full (Strict)**, **Always Use HTTPS**, **Brotli**, and proxy (**orange cloud**) for `@` and `www`.

## Phase 4: Go-Live QA Checklist
- Run `audit_golive_qa(url)` and verify:
  - HTTPS valid with zero cert warnings + `http -> https` and `www <-> apex` redirects.
  - Corporate email send/receive intact (if MX existed).
  - Primary CTA (WhatsApp / form + fallback) works on mobile and desktop.
  - `robots.txt`, `sitemap.xml`, and `/aviso-de-privacidad/` return HTTP 200.
  - Zero broken assets, zero console errors, and `LCP < 1.5s`.
