import json
from src.memory.vector_store import VisionMemoryStore
from src.logger import get_logger

logger = get_logger("vision.tools.project_specs")


def create_landing_page_spec(
    company_name: str,
    sections: list = None,
    cta_goal: str = "Contactar por WhatsApp o Formulario",
    style_adjectives: list = None,
    palette_hex: list = None,
    typography: list = None,
    contact_channels: list = None,
    stack: str = "astro",
    traffic_source: str = "Orgánico / Ads",
    tracking: list = None,
    store: VisionMemoryStore = None,
) -> str:
    """
    Generates a formal CRO + Performance specification for a Landing Page.
    Dual-stack:
      - stack="astro" (default): Astro 5 + Tailwind CSS v4 + Cloudflare Pages (next-one-it/web pattern)
      - stack="nextjs": Next.js App Router static export + shadcn/ui (interactive apps)
    """
    if store is None:
        store = VisionMemoryStore()

    try:
        clean_name = company_name.strip() if company_name else "Cliente"
        clean_stack = (stack or "astro").strip().lower()
        if clean_stack not in ("astro", "nextjs"):
            clean_stack = "astro"

        sections_list = (
            [s.strip().capitalize() for s in sections]
            if sections
            else ["Hero", "PruebaSocial", "Beneficios", "Proceso3Pasos", "Testimonios", "Faq", "Contacto"]
        )
        adjectives = style_adjectives or ["moderno", "limpio", "elegante", "accesible"]
        colors = palette_hex or ["#0B1F3B", "#005AD6", "#00D4FF", "#F8FAFC"]
        typo = typography or ["Montserrat", "JetBrains Mono", "sans-serif"]
        channels = contact_channels or ["WhatsApp", "Formulario /api/contacto"]
        tracking_list = tracking or ["GTM", "GA4", "Meta Pixel"]

        is_astro = clean_stack == "astro"
        ext = "astro" if is_astro else "tsx"
        comp_dir = "src/components" if is_astro else "src/components/landing"

        component_hierarchy = {
            "Header": {
                "file": f"{comp_dir}/Navbar.{ext}" if is_astro else f"{comp_dir}/Header.{ext}",
                "description": f"Cabecera limpia con logotipo de {clean_name} y CTA único (sin menús que distraigan).",
            }
        }

        for sec in sections_list:
            component_hierarchy[sec] = {
                "file": f"{comp_dir}/{sec}.{ext}",
                "description": f"Componente modular CRO para la sección {sec} de {clean_name}.",
            }

        component_hierarchy["Footer"] = {
            "file": f"{comp_dir}/Footer.{ext}",
            "description": f"Pie de página minimalista con Aviso de Privacidad (/aviso-de-privacidad/) y datos canónicos de {clean_name}.",
        }

        tech_stack = (
            {
                "framework": "Astro 5 (output: 'static', compressHTML: true, trailingSlash: 'always')",
                "styling": "Tailwind CSS v4 (@tailwindcss/vite) + fuentes .woff2 autoalojadas con preload",
                "design_tokens": "W3C DTCG en src/styles/tokens.json (incluyendo variantes WCAG AA >= 4.5:1)",
                "ssot_data": "src/data/catalog.ts (cero datos de contacto hardcodeados en componentes)",
                "lead_capture": "functions/api/contacto.ts (honeypot + Turnstile + zona horaria local + fallback WhatsApp)",
                "security_headers": "public/_headers (CSP, HSTS preload, X-Frame-Options: DENY, caché inmutable /fonts/*)",
                "quality_gate": "npm run check:full (astro check && node --test tests/*.test.mjs && astro build)",
                "hosting_target": "Cloudflare Pages + Cloudflare DNS (SSL Full Strict)",
            }
            if is_astro
            else {
                "framework": "Next.js (App Router, static export)",
                "styling": "Tailwind CSS + Lucide React + shadcn/ui",
                "design_tokens": "W3C DTCG ($value, $type) exportado a CSS Variables",
                "ssot_data": "src/data/catalog.ts (fuente única de verdad)",
                "quality_gate": "npm run check:full (typecheck && node --test && next build)",
                "hosting_target": "Cloudflare Pages, Vercel o AWS S3/CloudFront",
            }
        )

        spec = {
            "project_type": "Landing Page CRO de Alto Rendimiento",
            "client": clean_name,
            "stack": clean_stack,
            "architecture": (
                "Astro 5 Estático + Cloudflare Pages Functions (Cero JS por defecto — Patrón next-one-it/web)"
                if is_astro
                else "Next.js App Router (100% Estático y Modular — Cero Auth / Cero BD)"
            ),
            "primary_cta_goal": cta_goal,
            "traffic_source": traffic_source,
            "tracking_ready": tracking_list,
            "style_adjectives": adjectives,
            "color_palette_hex": colors,
            "typography": typo,
            "contact_channels": channels,
            "tech_stack": tech_stack,
            "required_sections": sections_list,
            "component_structure": component_hierarchy,
            "cro_and_performance_targets": {
                "h1_max_words": 10,
                "above_the_fold_cta": True,
                "mobile_first_viewport": "360px-430px",
                "lcp_target_ms": 1500,
                "inp_target_ms": 200,
                "cls_target": 0.1,
                "wcag_min_contrast": "4.5:1 texto normal / 3.0:1 texto grande",
            },
            "seo_metadata": {
                "title": f"{clean_name} — Sitio Oficial",
                "description": f"Descubre {clean_name}. {cta_goal}.",
                "legal_route": "/aviso-de-privacidad/",
                "open_graph": {
                    "type": "website",
                    "locale": "es_MX",
                    "site_name": clean_name,
                    "image": "/og-image.png (1200x630)",
                },
            },
            "rules": [
                "One Page, One Goal: un solo CTA principal visible above-the-fold sin menús distractores",
                "Arquitectura modular estricta: página índice <= 30 líneas importando componentes y datos desde src/data/catalog.ts",
                "Contraste estricto WCAG 2.2 AA (4.5:1 texto normal, 3.0:1 texto grande) validado automáticamente en tests",
                "Meta LCP < 1.5s: fuentes .woff2 locales con preload, imágenes WebP/AVIF (Hero prioritario, resto lazy)",
                "Cero dependencias de autenticación, sesiones de servidor o bases de datos relacionales; correo público separado de correos internos",
                "Puerta de calidad obligatoria: npm run check:full en verde antes de pasar a Fase 3 (Cloudflare)",
            ],
        }

        doc_id = f"spec_landing_{clean_name.lower().replace(' ', '_')}"
        store.add_memory(
            doc_id=doc_id,
            text=json.dumps(spec, ensure_ascii=False),
            metadata={"type": "landing_page_spec", "client": clean_name, "stack": clean_stack},
        )

        logger.info("Landing page spec (%s) generated and indexed for client: %s", clean_stack, clean_name)
        return json.dumps(spec, indent=2, ensure_ascii=False)

    except Exception as e:
        logger.error("Error generating landing page spec for %s: %s", company_name, e, exc_info=True)
        raise
