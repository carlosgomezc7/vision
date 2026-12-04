"""
project_state.py — Persistent 4-Phase CRO & Deployment state machine for VISION MCP.

Tracks each client website project in SQLite (WAL mode) across 4 strict phases:
  Phase 1: Discovery CRO & Resource Kit
  Phase 2: CRO + Performance Development (Dual-Stack Astro 5 / Next.js)
  Phase 3: Domain & Zero-Downtime Cloudflare Migration
  Phase 4: Production Deploy & Go-Live QA

Blocks advancing to the next phase until every mandatory gate in the current
phase is satisfied, and tells the agent which VISION MCP tools, .agents/skills/,
and lightweight subagents to use at each step.
"""

from __future__ import annotations

import json
import os
import re
import sqlite3
from datetime import datetime, timezone
from typing import Any

from src.config import DB_PATH
from src.logger import get_logger

logger = get_logger("vision.memory.project_state")

PHASE_DEFINITIONS: dict[int, dict[str, Any]] = {
    1: {
        "name": "Fase 1: Análisis de Requerimientos y Recursos (Discovery CRO)",
        "gates": {
            "single_cta_defined": "Objetivo único (One Page, One Goal) y CTA principal definidos",
            "offer_traffic_objections_defined": "Propuesta de valor, fuente de tráfico y 3 objeciones principales documentadas",
            "brand_kit_ready": "Kit mínimo verificado: logo SVG/PNG, paleta+acento, fotos reales, testimonios, contacto y Aviso de Privacidad",
        },
        "mcp_tools": [
            "get_client_listening_guide",
            "audit_client_readiness_score",
            "ingest_client_discovery",
        ],
        "skills": ["iniciar_proyecto", "web-discovery"],
        "subagent_hint": "Usa subagente `research` si hay que revisar sitios de referencia o PDFs largos del cliente sin inflar el contexto principal.",
    },
    2: {
        "name": "Fase 2: Desarrollo y Buenas Prácticas (CRO + Rendimiento)",
        "gates": {
            "wcag_tokens_verified": "Tokens W3C DTCG generados y contraste WCAG 2.2 AA (>= 4.5:1) validado",
            "cro_anatomy_h1_ok": "Anatomía CRO completa (H1 único <= 10 palabras, CTA above-the-fold, 3 pasos, FAQ objeciones)",
            "tracking_slots_ready": "Snippets/espacios listos para GTM, GA4 o Meta Pixel y eventos de conversión en CTA",
            "ssot_and_headers_ready": "Datos en SSOT src/data/, fuentes .woff2 locales, public/_headers y /aviso-de-privacidad/",
            "check_full_passed": "npm run check:full (typecheck + node --test WCAG/marca/API + build) en verde y meta LCP < 1.5s",
        },
        "mcp_tools": [
            "generate_design_tokens_w3c",
            "audit_theme_palette",
            "export_tokens_to_stylesheet",
            "create_landing_page_specification",
            "check_performance_budget",
        ],
        "skills": [
            "cro-copywriter",
            "diseno_ux_consultor",
            "ui-ux-pro-max",
            "desarrollador_web",
            "cloudflare-landing-production",
        ],
        "subagent_hint": "Delega QA local (`npm run check:full`, conteo de palabras H1, alt tags, SSOT) a un subagente en modelo `flash_lite` para devolver solo resumen PASS/FAIL.",
    },
    3: {
        "name": "Fase 3: Dominio y Migración a Cloudflare sin Caídas",
        "gates": {
            "domain_strategy_confirmed": "Caso A (registro a nombre del cliente + WHOIS) o Caso B (migración de dominio existente) confirmado",
            "dns_backup_saved": "Respaldo previo de registros DNS (A, CNAME, MX, TXT/SPF/DKIM/DMARC) guardado en disco",
            "mail_records_grey_cloud": "Registros MX y TXT de correo intactos en modo DNS Only (nube gris) en Cloudflare",
            "ssl_full_strict_https": "Nameservers propagados, SSL/TLS Full (Strict), Always Use HTTPS, Brotli y nube naranja en @/www",
        },
        "mcp_tools": ["audit_domain_dns", "cloudflare MCP (cuando aplique)"],
        "skills": ["cloudflare-landing-production"],
        "subagent_hint": "Delega la auditoría DNS a un subagente en modelo `flash` para inspeccionar registros y reportar solo bloqueadores.",
    },
    4: {
        "name": "Fase 4: Despliegue y QA Pre-Lanzamiento (Go-Live)",
        "gates": {
            "https_and_redirects_ok": "HTTPS sin advertencias + redirección http->https y www<->raíz verificadas",
            "corporate_mail_verified": "Correos corporativos envían y reciben sin problemas (o N/A si no existían)",
            "cta_mobile_desktop_ok": "CTA principal (WhatsApp/formulario + fallback) probado en móvil y escritorio",
            "seo_legal_files_ok": "robots.txt, sitemap.xml y enlace funcional a /aviso-de-privacidad/ verificados",
            "performance_validated": "Rendimiento validado sin recursos rotos, imágenes pesadas ni errores en consola",
        },
        "mcp_tools": ["audit_golive_qa", "log_retrospective"],
        "skills": ["cloudflare-landing-production"],
        "subagent_hint": "Usa `audit_golive_qa` (o subagente `web-performance-auditor` / `flash`) para validar producción y registrar lecciones con `log_retrospective`.",
    },
}


def _slugify(value: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9]+", "-", (value or "").strip().lower()).strip("-")
    return clean or "proyecto-web"


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _default_gates() -> dict[str, bool]:
    gates: dict[str, bool] = {}
    for phase_def in PHASE_DEFINITIONS.values():
        for key in phase_def["gates"]:
            gates[key] = False
    return gates


class ProjectStateStore:
    """SQLite-backed state machine for VISION 4-Phase web project workflows."""

    def __init__(self, db_path: str | os.PathLike | None = None):
        self.db_path = str(db_path or DB_PATH)
        parent = os.path.dirname(self.db_path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=10.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS project_workflows (
                    project_slug TEXT PRIMARY KEY,
                    client_name TEXT NOT NULL,
                    domain TEXT NOT NULL DEFAULT '',
                    stack TEXT NOT NULL DEFAULT 'astro',
                    current_phase INTEGER NOT NULL DEFAULT 1,
                    status TEXT NOT NULL DEFAULT 'in_progress',
                    gates_json TEXT NOT NULL,
                    metadata_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )

    def _format_project_status(self, row: sqlite3.Row) -> dict[str, Any]:
        phase = int(row["current_phase"])
        phase_def = PHASE_DEFINITIONS[phase]
        gates = json.loads(row["gates_json"])
        metadata = json.loads(row["metadata_json"])

        phase_gate_keys = list(phase_def["gates"].keys())
        completed = [k for k in phase_gate_keys if gates.get(k) is True]
        missing = [
            {"gate": k, "requirement": phase_def["gates"][k]}
            for k in phase_gate_keys
            if not gates.get(k)
        ]

        skills = list(phase_def["skills"])
        if phase == 2 and row["stack"] == "nextjs" and "shadcn" not in skills:
            skills.append("shadcn")

        return {
            "project_slug": row["project_slug"],
            "client_name": row["client_name"],
            "domain": row["domain"],
            "stack": row["stack"],
            "current_phase": phase,
            "phase_name": phase_def["name"],
            "status": row["status"],
            "phase_progress": f"{len(completed)}/{len(phase_gate_keys)}",
            "completed_gates": completed,
            "missing_gates": missing,
            "ready_to_advance": len(missing) == 0,
            "recommended_mcp_tools": phase_def["mcp_tools"],
            "recommended_skills": skills,
            "subagent_hint": phase_def["subagent_hint"],
            "notes": metadata.get("notes", ""),
            "updated_at": row["updated_at"],
        }

    def start_project(
        self,
        client_name: str,
        project_slug: str = "",
        domain: str = "",
        stack: str = "astro",
        notes: str = "",
    ) -> dict[str, Any]:
        clean_client = (client_name or "").strip()
        if not clean_client:
            raise ValueError("client_name es obligatorio para iniciar un proyecto.")

        clean_stack = (stack or "astro").strip().lower()
        if clean_stack not in ("astro", "nextjs"):
            raise ValueError("stack debe ser 'astro' (default Landing Page) o 'nextjs' (app interactiva).")

        slug = _slugify(project_slug or clean_client)
        now = _utc_now_iso()

        with self._connect() as conn:
            existing = conn.execute(
                "SELECT * FROM project_workflows WHERE project_slug = ?", (slug,)
            ).fetchone()
            if existing:
                res = self._format_project_status(existing)
                res["already_existed"] = True
                return res

            gates = _default_gates()
            metadata = {"notes": notes} if notes else {}
            conn.execute(
                """
                INSERT INTO project_workflows (
                    project_slug, client_name, domain, stack, current_phase,
                    status, gates_json, metadata_json, created_at, updated_at
                ) VALUES (?, ?, ?, ?, 1, 'in_progress', ?, ?, ?, ?)
                """,
                (
                    slug,
                    clean_client,
                    (domain or "").strip().lower(),
                    clean_stack,
                    json.dumps(gates, ensure_ascii=False),
                    json.dumps(metadata, ensure_ascii=False),
                    now,
                    now,
                ),
            )
            row = conn.execute(
                "SELECT * FROM project_workflows WHERE project_slug = ?", (slug,)
            ).fetchone()

        res = self._format_project_status(row)
        res["already_existed"] = False
        return res

    def get_status(self, project_slug: str) -> dict[str, Any]:
        slug = _slugify(project_slug)
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM project_workflows WHERE project_slug = ?", (slug,)
            ).fetchone()
        if not row:
            raise ValueError(f"Proyecto '{slug}' no encontrado. Usa action='start' o action='list'.")
        return self._format_project_status(row)

    def update_project(
        self,
        project_slug: str,
        gate_updates: dict[str, bool] | None = None,
        domain: str | None = None,
        stack: str | None = None,
        notes: str | None = None,
    ) -> dict[str, Any]:
        slug = _slugify(project_slug)
        valid_gates = set(_default_gates().keys())

        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM project_workflows WHERE project_slug = ?", (slug,)
            ).fetchone()
            if not row:
                raise ValueError(f"Proyecto '{slug}' no encontrado.")

            gates = json.loads(row["gates_json"])
            metadata = json.loads(row["metadata_json"])
            unknown_gates: list[str] = []

            if gate_updates:
                for key, val in gate_updates.items():
                    if key in valid_gates:
                        gates[key] = bool(val)
                    else:
                        unknown_gates.append(key)

            new_domain = row["domain"] if domain is None else domain.strip().lower()
            new_stack = row["stack"]
            if stack is not None:
                clean_stack = stack.strip().lower()
                if clean_stack not in ("astro", "nextjs"):
                    raise ValueError("stack debe ser 'astro' o 'nextjs'.")
                new_stack = clean_stack

            if notes is not None:
                metadata["notes"] = notes

            now = _utc_now_iso()
            conn.execute(
                """
                UPDATE project_workflows
                SET domain = ?, stack = ?, gates_json = ?, metadata_json = ?, updated_at = ?
                WHERE project_slug = ?
                """,
                (
                    new_domain,
                    new_stack,
                    json.dumps(gates, ensure_ascii=False),
                    json.dumps(metadata, ensure_ascii=False),
                    now,
                    slug,
                ),
            )
            updated_row = conn.execute(
                "SELECT * FROM project_workflows WHERE project_slug = ?", (slug,)
            ).fetchone()

        res = self._format_project_status(updated_row)
        if unknown_gates:
            res["ignored_unknown_gates"] = unknown_gates
        return res

    def advance_phase(self, project_slug: str) -> dict[str, Any]:
        slug = _slugify(project_slug)
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM project_workflows WHERE project_slug = ?", (slug,)
            ).fetchone()
            if not row:
                raise ValueError(f"Proyecto '{slug}' no encontrado.")

            status_data = self._format_project_status(row)
            if status_data["missing_gates"]:
                return {
                    "advanced": False,
                    "reason": "No puedes saltar de fase: existen requisitos pendientes obligatorios.",
                    "blocked_by": status_data["missing_gates"],
                    "project": status_data,
                }

            current_phase = int(row["current_phase"])
            now = _utc_now_iso()

            if current_phase < 4:
                next_phase = current_phase + 1
                conn.execute(
                    """
                    UPDATE project_workflows
                    SET current_phase = ?, updated_at = ?
                    WHERE project_slug = ?
                    """,
                    (next_phase, now, slug),
                )
            else:
                conn.execute(
                    """
                    UPDATE project_workflows
                    SET status = 'launched', updated_at = ?
                    WHERE project_slug = ?
                    """,
                    (now, slug),
                )

            updated_row = conn.execute(
                "SELECT * FROM project_workflows WHERE project_slug = ?", (slug,)
            ).fetchone()

        new_status = self._format_project_status(updated_row)
        return {
            "advanced": True,
            "previous_phase": current_phase,
            "current_phase": new_status["current_phase"],
            "status": new_status["status"],
            "project": new_status,
        }

    def list_projects(self) -> dict[str, Any]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT project_slug, client_name, domain, stack, current_phase, status, updated_at
                FROM project_workflows
                ORDER BY updated_at DESC
                """
            ).fetchall()

        projects = [
            {
                "project_slug": r["project_slug"],
                "client_name": r["client_name"],
                "domain": r["domain"],
                "stack": r["stack"],
                "current_phase": r["current_phase"],
                "phase_name": PHASE_DEFINITIONS[int(r["current_phase"])]["name"],
                "status": r["status"],
                "updated_at": r["updated_at"],
            }
            for r in rows
        ]
        return {"total": len(projects), "projects": projects}


def manage_web_project_action(
    action: str,
    project_slug: str = "",
    client_name: str = "",
    domain: str = "",
    stack: str | None = None,
    gate_updates: dict[str, bool] | None = None,
    notes: str | None = None,
    state_store: ProjectStateStore | None = None,
) -> str:
    """Unified dispatcher for the VISION 4-Phase web project state machine."""
    store = state_store or ProjectStateStore()
    act = (action or "").strip().lower()

    if act == "start":
        result = store.start_project(
            client_name=client_name or project_slug,
            project_slug=project_slug,
            domain=domain,
            stack=stack or "astro",
            notes=notes or "",
        )
    elif act == "status":
        result = store.get_status(project_slug)
    elif act == "update":
        result = store.update_project(
            project_slug=project_slug,
            gate_updates=gate_updates,
            domain=domain if domain else None,
            stack=stack,
            notes=notes,
        )
    elif act == "advance":
        result = store.advance_phase(project_slug)
    elif act == "list":
        result = store.list_projects()
    else:
        raise ValueError("action debe ser uno de: 'start', 'status', 'update', 'advance', 'list'.")

    return json.dumps(result, indent=2, ensure_ascii=False)
