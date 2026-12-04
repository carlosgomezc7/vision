# Performance Budget & Core Web Vitals (CRO Standard)

Every VISION Landing Page enforces strict Core Web Vitals targets:

- **LCP < 1.5s** (aggressive CRO target for Ads and mobile traffic):
  - Self-host `.woff2` variable fonts in `public/fonts/` with `<link rel="preload" as="font" crossorigin>` and `font-display: swap`.
  - Use `WebP`/`AVIF` images with eager/priority loading ONLY on the Hero visual and `loading="lazy"` on below-the-fold images.
  - Ship zero blocking JavaScript by default (Astro 5 static output).
- **INP < 200ms**: Avoid heavy JS bundles on initial load; animate only GPU-friendly properties (`transform`, `opacity`).
- **CLS <= 0.1**: Explicit dimensions (`width`/`height`) on images and icons, immutable cache headers on `/fonts/*` and `/_astro/*`.
