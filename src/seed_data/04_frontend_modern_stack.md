# Modern Dual-Stack Frontend for Landing Pages

VISION uses a pragmatic dual-stack strategy proven in production:

1. **Default for Landing Pages & Corporate Sites (`stack="astro"` — `next-one-it/web` blueprint):**
   - Framework: **Astro 5** (`output: "static"`, `compressHTML: true`, `trailingSlash: "always"`).
   - Styling: **Tailwind CSS v4** (`@tailwindcss/vite`) + self-hosted `.woff2` variable fonts with `<link rel="preload">`.
   - Animations: Progressive CSS / GSAP respecting `prefers-reduced-motion: reduce`.
   - Lead Capture: Cloudflare Pages Functions (`functions/api/contacto.ts`) with honeypot + Turnstile + WhatsApp fallback.
2. **Secondary for Interactive Web Apps (`stack="nextjs"`):**
   - Framework: **Next.js App Router** + `shadcn/ui` + `lucide-react` when rich client-side React state is required.
