"""
cloudflare_dns_tool.py — Phase 3 Domain & Zero-Downtime Cloudflare Migration auditor.

Performs live DNS lookups via Cloudflare DNS-over-HTTPS (DoH) using Python stdlib only,
detects active corporate email records (MX, SPF, DMARC), saves a timestamped JSON backup
before any DNS change, and returns the exact Case A / Case B migration protocol.
"""

from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from src.config import DATA_DIR
from src.logger import get_logger

logger = get_logger("vision.tools.cloudflare_dns_tool")

DOH_ENDPOINT = "https://cloudflare-dns.com/dns-query"
RECORD_TYPES = ("A", "AAAA", "CNAME", "NS", "MX", "TXT")


def _normalize_domain(raw_domain: str) -> str:
    clean = (raw_domain or "").strip().lower()
    clean = re.sub(r"^https?://", "", clean)
    clean = clean.split("/")[0].split(":")[0].strip(".")
    if clean.startswith("www."):
        clean = clean[4:]
    if not clean or "." not in clean or not re.match(r"^[a-z0-9.-]+$", clean):
        raise ValueError(f"Dominio inválido: '{raw_domain}'. Usa formato ejemplo.mx o ejemplo.com.")
    return clean


def _default_doh_fetch(name: str, rtype: str, timeout: int = 8) -> dict[str, Any]:
    params = urllib.parse.urlencode({"name": name, "type": rtype})
    url = f"{DOH_ENDPOINT}?{params}"
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/dns-json",
            "User-Agent": "VISION-MCP-DNS-Auditor/2.0",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _extract_answers(payload: dict[str, Any]) -> list[dict[str, Any]]:
    answers = payload.get("Answer") or []
    return [
        {
            "name": a.get("name", ""),
            "type": a.get("type"),
            "ttl": a.get("TTL"),
            "data": str(a.get("data", "")).strip('"'),
        }
        for a in answers
    ]


def audit_domain_dns_records(
    domain: str,
    save_backup: bool = True,
    backup_dir: str | Path | None = None,
    doh_fetcher: Callable[[str, str], dict[str, Any]] | None = None,
) -> str:
    """
    Audits live DNS records (A, AAAA, CNAME, NS, MX, TXT, _dmarc) via Cloudflare DoH,
    saves a pre-migration JSON backup, and returns the Phase 3 Cloudflare protocol.
    """
    clean_domain = _normalize_domain(domain)
    fetcher = doh_fetcher or _default_doh_fetch

    records: dict[str, list[dict[str, Any]]] = {}
    errors: list[str] = []

    for rtype in RECORD_TYPES:
        try:
            res = fetcher(clean_domain, rtype)
            records[rtype] = _extract_answers(res)
        except Exception as exc:
            logger.warning("DNS lookup failed for %s %s: %s", clean_domain, rtype, exc)
            records[rtype] = []
            errors.append(f"{rtype}: {exc}")

    # Check DMARC specifically at _dmarc.<domain>
    try:
        dmarc_res = fetcher(f"_dmarc.{clean_domain}", "TXT")
        records["DMARC"] = _extract_answers(dmarc_res)
    except Exception as exc:
        records["DMARC"] = []
        errors.append(f"DMARC: {exc}")

    # Check www CNAME/A
    try:
        www_res = fetcher(f"www.{clean_domain}", "CNAME")
        records["WWW_CNAME"] = _extract_answers(www_res)
    except Exception:
        records["WWW_CNAME"] = []

    ns_values = [r["data"].lower() for r in records.get("NS", [])]
    mx_values = [r["data"] for r in records.get("MX", [])]
    txt_values = [r["data"] for r in records.get("TXT", [])]
    dmarc_values = [r["data"] for r in records.get("DMARC", [])]

    has_any_dns = any(bool(records.get(k)) for k in ("A", "AAAA", "CNAME", "NS", "MX", "TXT"))
    uses_cloudflare_ns = any("ns.cloudflare.com" in ns for ns in ns_values)
    has_corporate_mail = len(mx_values) > 0
    has_spf = any("v=spf1" in t.lower() for t in txt_values)
    has_dmarc = any("v=dmarc1" in d.lower() for d in dmarc_values)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    backup_path_str = ""
    if save_backup and has_any_dns:
        target_dir = Path(backup_dir) if backup_dir else (DATA_DIR / "dns_backups")
        target_dir.mkdir(parents=True, exist_ok=True)
        backup_file = target_dir / f"{clean_domain}_{timestamp}.json"
        backup_payload = {
            "domain": clean_domain,
            "captured_at_utc": timestamp,
            "records": records,
        }
        backup_file.write_text(json.dumps(backup_payload, indent=2, ensure_ascii=False), encoding="utf-8")
        backup_path_str = str(backup_file)

    if not has_any_dns:
        case = "CASO_A_SIN_DOMINIO_O_SIN_DNS"
        protocol = [
            f"El dominio '{clean_domain}' no devolvió registros DNS activos (posiblemente disponible o sin zona configurada).",
            "Si aún no está registrado: sugiere opciones cortas sin guiones ni números (.com o .mx) y regístralo SIEMPRE a nombre del cliente con privacidad WHOIS activada.",
            "Una vez registrado, agrégalo a Cloudflare y apunta @ y www con proxy (nube naranja) + SSL Full (Strict).",
        ]
    else:
        case = "CASO_B_MIGRACION_CLOUDFLARE_SIN_CAIDAS"
        protocol = [
            f"1. Respaldo DNS guardado en: {backup_path_str or 'no guardado (save_backup=False)'}.",
            (
                "2. ALERTA CORREO ACTIVO (MX detectados): verifica en Cloudflare que todos los registros MX y TXT "
                "(SPF, DKIM, DMARC) queden intactos y en modo DNS Only (nube gris). NUNCA proxificar registros de correo."
                if has_corporate_mail
                else "2. No se detectaron registros MX activos; verifica con el cliente si usa correo corporativo antes del cambio."
            ),
            (
                "3. Nameservers: el dominio YA apunta a Cloudflare."
                if uses_cloudflare_ns
                else "3. Reemplaza los Nameservers en el registrador actual por los 2 asignados por Cloudflare y valida propagación."
            ),
            "4. Seguridad SSL: configura SSL/TLS en modo Full (Strict), activa Always Use HTTPS, Auto Minify / Brotli y mantén nube naranja en @ y www.",
        ]

    report = {
        "domain": clean_domain,
        "case": case,
        "uses_cloudflare_ns": uses_cloudflare_ns,
        "email_protection": {
            "has_corporate_mail_mx": has_corporate_mail,
            "mx_records": mx_values,
            "has_spf": has_spf,
            "has_dmarc": has_dmarc,
            "dkim_note": "Valida los selectores DKIM del proveedor de correo (ej. default._domainkey, google._domainkey) en el registrador origen antes de cambiar NS.",
        },
        "dns_summary": {
            "A": [r["data"] for r in records.get("A", [])],
            "AAAA": [r["data"] for r in records.get("AAAA", [])],
            "CNAME": [r["data"] for r in records.get("CNAME", [])],
            "WWW_CNAME": [r["data"] for r in records.get("WWW_CNAME", [])],
            "NS": ns_values,
        },
        "backup_file": backup_path_str,
        "protocol_steps": protocol,
        "errors": errors,
    }
    return json.dumps(report, indent=2, ensure_ascii=False)
