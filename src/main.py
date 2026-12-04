import sys
from pathlib import Path

# Allow direct execution (python src/main.py) by adding the project root to sys.path
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from fastmcp import FastMCP
from src.memory.vector_store import VisionMemoryStore
from src.memory.seeder import seed_vision_mind
from src.memory.project_state import ProjectStateStore, manage_web_project_action
from src.tools.architecture_tool import get_architecture_blueprint
from src.tools.retrospect_tool import record_lesson_learned
from src.tools.ux_design_tool import (
    validate_wcag_contrast,
    generate_w3c_design_tokens,
    audit_performance_budget,
)
from src.tools.project_specs import create_landing_page_spec
from src.tools.discovery_ingest import ingest_discovery_data, audit_client_readiness, get_client_intake_guide
from src.tools.tokens_exporter import export_tokens_to_css, audit_full_palette
from src.tools.knowledge_tool import ingest_knowledge_document
from src.tools.cloudflare_dns_tool import audit_domain_dns_records
from src.tools.golive_qa_tool import audit_golive_url
from src.logger import setup_logging, get_logger
from src.config import LOG_FILE

# Configure logging before any other operation
setup_logging(log_file=LOG_FILE)
logger = get_logger("vision.main")

# Keep SYSTEM_INSTRUCTIONS lean (~350 tokens) to save tokens on every turn.
# Full 4-Phase playbook is exposed on-demand via @mcp.resource("vision://playbook/landing-cro").
SYSTEM_INSTRUCTIONS = """
VISION MCP — Arquitecto Web y Especialista en Conversión (CRO)
==============================================================
Orquestas el ciclo completo de Landing Pages de alto rendimiento en 4 Fases estrictas.
NUNCA te saltes fases ni asumas datos faltantes; valida cada etapa con `manage_web_project` antes de avanzar.

Fases obligatorias:
1. Discovery CRO: 1 CTA único (One Page, One Goal), oferta/tráfico/3 objeciones y Kit Mínimo de Recursos.
2. Desarrollo CRO + Rendimiento: Dual-stack (Astro 5 + Tailwind v4 + Cloudflare Pages por defecto; Next.js solo para apps), H1 <= 10 palabras, LCP < 1.5s, WCAG 2.2 AA (>= 4.5:1), Tracking (GTM/GA4/Meta Pixel), SSOT src/data/, _headers y `npm run check:full`.
3. Dominio y Cloudflare sin caídas: `audit_domain_dns` (respaldo JSON previo, MX/SPF/DKIM/DMARC en nube gris, SSL Full Strict, Always Use HTTPS, Brotli).
4. Despliegue y QA Go-Live: `audit_golive_qa` (HTTPS, redirecciones, robots.txt, sitemap.xml, aviso de privacidad, correos y CTA).

Directrices de respuesta y ahorro de tokens:
- Indica siempre en qué Fase estás y qué dato/acción falta.
- Lee `vision://playbook/landing-cro` solo cuando necesites el manual detallado.
- Activa únicamente la skill recomendada por `manage_web_project` para la fase actual.
"""

PLAYBOOK_LANDING_CRO = """# Playbook Maestro VISION — Ciclo de 4 Fases (CRO + Cloudflare + Go-Live)

## Regla de Oro
No te saltes fases ni asumas datos faltantes. Usa `manage_web_project(action="start"|"status"|"update"|"advance")` para persistir estado y bloquear avances prematuros.

## FASE 1: Análisis de Requerimientos y Recursos (Discovery CRO)
- **Objetivo único (One Page, One Goal):** Define 1 CTA principal (WhatsApp, formulario, agenda o compra). Rechaza menús complejos.
- **Oferta y Audiencia:** Propuesta de valor, fuente de tráfico (Meta Ads, Google Ads, orgánico) y 3 objeciones principales.
- **Kit Mínimo de Recursos:** Logo (SVG/PNG sin fondo), colores (primario + acento), fotos reales, testimonios verificables, WhatsApp/correo receptor y Aviso de Privacidad.
- **Skills:** `iniciar_proyecto`, `web-discovery`. **Tools:** `manage_web_project`, `get_client_listening_guide`, `audit_client_readiness_score`, `ingest_client_discovery`.

## FASE 2: Desarrollo y Buenas Prácticas (CRO + Rendimiento)
- **Anatomía CRO:** Hero above-the-fold (`H1` único <= 10 palabras + subtítulo + visual + CTA visible), prueba social, beneficios escaneables, proceso en 3 pasos, testimonios, FAQ de objeciones, CTA final + footer minimalista.
- **Stack Dual:** Astro 5 (`output: 'static'`, `compressHTML: true`, `trailingSlash: 'always'`) + Tailwind v4 + Cloudflare Pages por defecto; Next.js App Router + `shadcn/ui` solo para apps interactivas.
- **Patrón Producción (`next-one-it/web`):** Fuentes `.woff2` locales con `preload`, SSOT `src/data/catalog.ts`, separación de correo público/interno, `functions/api/contacto.ts` (honeypot + Turnstile + zona horaria local + `ok:true` + fallback WhatsApp), `public/_headers` y `npm run check:full` (`typecheck && node --test && build`).
- **Rendimiento & Tracking:** Mobile-first (360–430px), meta `LCP < 1.5s`, WCAG 2.2 AA (>= 4.5:1), snippets listos para GTM/GA4/Meta Pixel.
- **Skills:** `cro-copywriter`, `diseno_ux_consultor`, `ui-ux-pro-max`, `desarrollador_web`, `cloudflare-landing-production` (y `shadcn` solo en Next.js).

## FASE 3: Dominio y Migración a Cloudflare sin Caídas
- **Caso A (sin dominio):** Opciones cortas sin guiones/números (`.com`/`.mx`), registrar a nombre del cliente con WHOIS privado.
- **Caso B (con dominio):**
  1. Respaldo previo con `audit_domain_dns(domain)` (A, CNAME, MX, TXT/SPF/DKIM/DMARC).
  2. Alta en Cloudflare manteniendo MX y TXT de correo intactos en **DNS Only (nube gris)**.
  3. Reemplazo de Nameservers en registrador origen y validación de propagación.
  4. SSL/TLS **Full (Strict)**, **Always Use HTTPS**, **Brotli** y proxy (**nube naranja**) en `@` y `www`.

## FASE 4: Despliegue y QA Pre-Lanzamiento (Go-Live)
- Desplegar en Cloudflare Pages (o servidor/contenedor) y vincular dominio/subdominio.
- Ejecutar `audit_golive_qa(url)` y confirmar checklist: HTTPS + redirecciones, correos corporativos, CTA móvil/desktop, `robots.txt` + `sitemap.xml` + `/aviso-de-privacidad/`, rendimiento sin errores en consola.
- Registrar aprendizajes con `log_retrospective` y cerrar con `manage_web_project(action="advance")`.
"""

mcp = FastMCP("VISION - CTI Soluciones", instructions=SYSTEM_INSTRUCTIONS)

store = VisionMemoryStore()
project_state = ProjectStateStore()

try:
    seed_count = seed_vision_mind(store=store)
    logger.info("Memory initialized with %d seed knowledge documents.", seed_count)
except Exception as e:
    logger.error("Error seeding memory: %s", e, exc_info=True)


def _safe_tool_call(func, *args, **kwargs) -> str:
    """Centralized wrapper to capture exceptions in MCP tools."""
    try:
        return func(*args, **kwargs)
    except Exception as e:
        logger.error("Error in MCP tool %s: %s", func.__name__, e, exc_info=True)
        return f"⚠️ Internal error in tool '{func.__name__}': {e}"


# ─── 4-Phase Orchestrator Tool (Unified for Token Efficiency) ───────────────

@mcp.tool()
def manage_web_project(
    action: str,
    project_slug: str = "",
    client_name: str = "",
    domain: str = "",
    stack: str = None,
    gate_updates: dict = None,
    notes: str = None,
) -> str:
    """Stateful 4-phase project gatekeeper. action: 'start' | 'status' | 'update' | 'advance' | 'list'."""
    return _safe_tool_call(
        manage_web_project_action,
        action=action,
        project_slug=project_slug,
        client_name=client_name,
        domain=domain,
        stack=stack,
        gate_updates=gate_updates,
        notes=notes,
        state_store=project_state,
    )


# ─── Phase 1: Discovery & Specification Tools ──────────────────────────────

@mcp.tool()
def get_client_listening_guide(focus_area: str = "all") -> str:
    """Returns the Spanish CRO listening guide mapping client questions to VISION MCP tools."""
    return _safe_tool_call(get_client_intake_guide, focus_area)


@mcp.tool()
def audit_client_readiness_score(payload: dict) -> str:
    """Audits Phase 1 discovery brief, returning readiness score (0-100%), CRO kit status, and follow-up questions."""
    return _safe_tool_call(audit_client_readiness, payload, store=store)


@mcp.tool()
def ingest_client_discovery(payload: dict) -> str:
    """Ingests and indexes a validated client discovery brief into VISION FTS5 memory."""
    return _safe_tool_call(ingest_discovery_data, payload, store=store)


@mcp.tool()
def create_landing_page_specification(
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
) -> str:
    """Generates a modular CRO Landing Page spec (default stack='astro' + Cloudflare Pages, or 'nextjs')."""
    return _safe_tool_call(
        create_landing_page_spec,
        company_name=company_name,
        sections=sections,
        cta_goal=cta_goal,
        style_adjectives=style_adjectives,
        palette_hex=palette_hex,
        typography=typography,
        contact_channels=contact_channels,
        stack=stack,
        traffic_source=traffic_source,
        tracking=tracking,
        store=store,
    )


# ─── Phase 2: UX, WCAG, Design Tokens & Performance Tools ──────────────────

@mcp.tool()
def check_wcag_accessibility(fg_hex: str, bg_hex: str, is_large_text: bool = False) -> str:
    """Validates strict WCAG 2.2 AA contrast (4.5:1 normal, 3.0:1 large) without rounding."""
    return _safe_tool_call(validate_wcag_contrast, fg_hex, bg_hex, is_large_text)


@mcp.tool()
def generate_design_tokens_w3c(color_palette: dict, typography: dict = None, spacing: dict = None) -> str:
    """Generates W3C DTCG design tokens ($value, $type, $description)."""
    return _safe_tool_call(generate_w3c_design_tokens, color_palette, typography, spacing)


@mcp.tool()
def export_tokens_to_stylesheet(tokens_input: dict, format_type: str = "css_variables") -> str:
    """Exports W3C DTCG tokens to CSS variables or Tailwind theme config."""
    return _safe_tool_call(export_tokens_to_css, tokens_input, format_type)


@mcp.tool()
def audit_theme_palette(palette: dict) -> str:
    """Audits cross-pairings of a corporate color palette against WCAG 2.2 AA."""
    return _safe_tool_call(audit_full_palette, palette)


@mcp.tool()
def check_performance_budget(framework: str, estimated_js_kb: float, animations_count: int) -> str:
    """Audits Core Web Vitals budget (LCP < 1.5s, INP < 200ms, CLS <= 0.1)."""
    return _safe_tool_call(audit_performance_budget, framework, estimated_js_kb, animations_count)


# ─── Phase 3 & 4: Cloudflare DNS Migration & Go-Live QA Tools ──────────────

@mcp.tool()
def audit_domain_dns(domain: str, save_backup: bool = True) -> str:
    """Phase 3: Live DoH DNS audit (A/CNAME/NS/MX/SPF/DMARC), JSON backup, and zero-downtime Cloudflare guide."""
    return _safe_tool_call(audit_domain_dns_records, domain, save_backup)


@mcp.tool()
def audit_golive_qa(url: str, privacy_path: str = "/aviso-de-privacidad/") -> str:
    """Phase 4: Live HTTP/HTTPS Go-Live QA (SSL, redirects, security headers, robots/sitemap/privacy, H1/SEO)."""
    return _safe_tool_call(audit_golive_url, url, privacy_path)


# ─── Knowledge & Long-Term Memory Tools ────────────────────────────────────

@mcp.tool()
def query_vision_memory(query: str) -> str:
    """Searches VISION synthetic memory using SQLite FTS5 BM25 ranking."""
    return _safe_tool_call(_query_vision_memory_impl, query)


def _query_vision_memory_impl(query: str) -> str:
    results = store.query_memory(query, n_results=3)
    docs = results.get("documents", [[]])[0]
    if not docs:
        return "No relevant memories found."
    return "\n\n".join(docs)


@mcp.tool()
def ingest_custom_document(title: str, category: str, content: str, tags: list = None) -> str:
    """Indexes external brand manuals, policies, or reference documents into VISION memory."""
    return _safe_tool_call(ingest_knowledge_document, title, category, content, tags, store=store)


@mcp.tool()
def consult_architecture(topic: str) -> str:
    """Queries landing page blueprints, CRO guides, and Cloudflare patterns in memory."""
    return _safe_tool_call(get_architecture_blueprint, topic, store=store)


@mcp.tool()
def log_retrospective(project_name: str, lesson: str) -> str:
    """Records a project lesson learned into long-term VISION memory."""
    return _safe_tool_call(record_lesson_learned, project_name, lesson, store=store)


# ─── Resources & Prompts (On-Demand Progressive Disclosure) ────────────────

@mcp.resource("config://system_context")
def get_system_context_resource() -> str:
    """Exposes VISION's concise system context."""
    return SYSTEM_INSTRUCTIONS


@mcp.resource("vision://playbook/landing-cro")
def get_landing_cro_playbook_resource() -> str:
    """Exposes the full 4-Phase CRO, Cloudflare Migration, and Go-Live Playbook on demand."""
    return PLAYBOOK_LANDING_CRO


@mcp.prompt()
def orchestrate_landing_page(client_name: str = "Nuevo Cliente") -> str:
    """Prompt maestro para guiar paso a paso la creación y lanzamiento de un sitio web en 4 Fases."""
    return (
        f"Inicia o continúa el proyecto web para '{client_name}' usando `manage_web_project`.\n"
        f"Indica siempre en qué Fase (1-4) estamos, qué requisitos faltan y qué skill/tool usar.\n\n"
        f"{PLAYBOOK_LANDING_CRO}"
    )


if __name__ == "__main__":
    logger.info("🚀 VISION MCP Server started and ready.")
    mcp.run()
