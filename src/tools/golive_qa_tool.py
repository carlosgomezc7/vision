"""
golive_qa_tool.py — Phase 4 Live HTTP/HTTPS Go-Live QA Auditor.

Validates a deployed website using Python stdlib only:
  - HTTPS availability and valid SSL certificate
  - http:// -> https:// redirect
  - Security headers (HSTS, CSP, X-Content-Type-Options, X-Frame-Options, Referrer-Policy, Permissions-Policy)
  - robots.txt, sitemap.xml, and /aviso-de-privacidad/
  - Basic CRO & SEO HTML invariants (single <h1> <= 10 words, <title>, meta description, Open Graph)
"""

from __future__ import annotations

import json
import re
import ssl
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable

from src.logger import get_logger

logger = get_logger("vision.tools.golive_qa_tool")

REQUIRED_SECURITY_HEADERS = (
    "strict-transport-security",
    "content-security-policy",
    "x-content-type-options",
    "x-frame-options",
    "referrer-policy",
    "permissions-policy",
)


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _default_http_fetch(url: str, follow_redirects: bool = True, timeout: int = 8) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": "VISION-MCP-GoLive-QA/2.0"})
    ctx = ssl.create_default_context()
    handlers: list[Any] = [urllib.request.HTTPSHandler(context=ctx)]
    if not follow_redirects:
        handlers.append(_NoRedirectHandler())
    opener = urllib.request.build_opener(*handlers)

    try:
        with opener.open(req, timeout=timeout) as resp:
            headers = {k.lower(): v for k, v in resp.headers.items()}
            body = resp.read(200_000).decode("utf-8", errors="ignore")
            return {
                "ok": True,
                "status": resp.status,
                "final_url": resp.geturl(),
                "headers": headers,
                "body": body,
                "error": "",
            }
    except urllib.error.HTTPError as err:
        headers = {k.lower(): v for k, v in err.headers.items()} if err.headers else {}
        return {
            "ok": False,
            "status": err.code,
            "final_url": url,
            "headers": headers,
            "body": "",
            "error": f"HTTP {err.code}",
        }
    except Exception as exc:
        return {
            "ok": False,
            "status": 0,
            "final_url": url,
            "headers": {},
            "body": "",
            "error": str(exc),
        }


def _strip_tags(html_fragment: str) -> str:
    text = re.sub(r"<[^>]+>", " ", html_fragment)
    return re.sub(r"\s+", " ", text).strip()


def _normalize_base_url(raw_url: str) -> str:
    clean = (raw_url or "").strip()
    if not clean:
        raise ValueError("URL obligatoria para ejecutar QA Go-Live.")
    if not clean.startswith(("http://", "https://")):
        clean = f"https://{clean}"
    parsed = urllib.parse.urlparse(clean)
    if not parsed.netloc:
        raise ValueError(f"URL inválida: '{raw_url}'.")
    return f"https://{parsed.netloc}"


def audit_golive_url(
    url: str,
    privacy_path: str = "/aviso-de-privacidad/",
    http_fetcher: Callable[..., dict[str, Any]] | None = None,
) -> str:
    """Runs Phase 4 automated HTTP/HTTPS, SEO, CRO and security-header QA checks."""
    base_https = _normalize_base_url(url)
    parsed = urllib.parse.urlparse(base_https)
    base_http = f"http://{parsed.netloc}/"
    fetcher = http_fetcher or _default_http_fetch

    passed: list[str] = []
    failed: list[str] = []
    warnings: list[str] = []

    # 1. HTTPS root check
    root_res = fetcher(f"{base_https}/", follow_redirects=True)
    if root_res["ok"] and root_res["status"] == 200 and str(root_res["final_url"]).startswith("https://"):
        passed.append("HTTPS activo con certificado válido (HTTP 200)")
    else:
        failed.append(f"HTTPS raíz falló ({root_res.get('status')} {root_res.get('error')})")

    # 2. HTTP -> HTTPS redirect check
    http_res = fetcher(base_http, follow_redirects=False)
    location = http_res.get("headers", {}).get("location", "")
    if http_res.get("status") in (301, 302, 307, 308) and location.startswith("https://"):
        passed.append(f"Redirección http -> https correcta ({http_res['status']} -> {location})")
    else:
        warnings.append(
            f"Verifica redirección http -> https (status={http_res.get('status')}, location='{location}')"
        )

    # 3. Security headers check
    headers = root_res.get("headers", {})
    missing_headers = [h for h in REQUIRED_SECURITY_HEADERS if h not in headers]
    if not missing_headers:
        passed.append("Todas las cabeceras de seguridad presentes (HSTS, CSP, X-Frame, nosniff, Referrer, Permissions)")
    else:
        warnings.append(f"Cabeceras de seguridad faltantes en public/_headers: {', '.join(missing_headers)}")

    # 4. robots.txt, sitemap.xml, privacy page
    clean_privacy = privacy_path if privacy_path.startswith("/") else f"/{privacy_path}"
    for path_label, path_val in (
        ("robots.txt", "/robots.txt"),
        ("sitemap.xml", "/sitemap.xml"),
        ("Aviso de Privacidad", clean_privacy),
    ):
        res = fetcher(f"{base_https}{path_val}", follow_redirects=True)
        if res["ok"] and res["status"] == 200:
            passed.append(f"{path_label} accesible ({path_val})")
        else:
            failed.append(f"{path_label} faltante o con error en {path_val} (HTTP {res.get('status')})")

    # 5. HTML SEO & CRO invariants
    body = root_res.get("body", "")
    if body:
        h1_matches = re.findall(r"<h1\b[^>]*>(.*?)</h1>", body, flags=re.IGNORECASE | re.DOTALL)
        if len(h1_matches) == 1:
            h1_text = _strip_tags(h1_matches[0])
            word_count = len(h1_text.split()) if h1_text else 0
            if word_count <= 10:
                passed.append(f"H1 único y conciso ({word_count} palabras): '{h1_text}'")
            else:
                warnings.append(f"H1 único pero extenso ({word_count} palabras, meta CRO <= 10): '{h1_text}'")
        elif len(h1_matches) == 0:
            failed.append("No se encontró etiqueta <h1> en la página principal")
        else:
            failed.append(f"Se encontraron {len(h1_matches)} etiquetas <h1> (debe existir solo 1)")

        if re.search(r"<title>[^<]+</title>", body, flags=re.IGNORECASE):
            passed.append("Etiqueta <title> presente")
        else:
            failed.append("Falta etiqueta <title>")

        if re.search(r'name=["\']description["\']', body, flags=re.IGNORECASE):
            passed.append("Meta description presente")
        else:
            failed.append("Falta meta description")

        if re.search(r'property=["\']og:title["\']', body, flags=re.IGNORECASE) and re.search(
            r'property=["\']og:image["\']', body, flags=re.IGNORECASE
        ):
            passed.append("Etiquetas Open Graph (og:title y og:image) presentes")
        else:
            warnings.append("Faltan etiquetas Open Graph completas (og:title y/o og:image)")

    manual_checks = [
        "Confirmar envío y recepción de correos corporativos (si el dominio tenía MX previos)",
        "Probar el CTA principal (WhatsApp o formulario /api/contacto + fallback) en móvil y escritorio",
        "Confirmar en DevTools / PageSpeed que LCP < 1.5s y no existen errores en consola",
    ]

    report = {
        "url": base_https,
        "status": "PASS" if not failed else "FAIL",
        "passed_count": len(passed),
        "failed_count": len(failed),
        "warnings_count": len(warnings),
        "passed_checks": passed,
        "failed_checks": failed,
        "warnings": warnings,
        "manual_checks_remaining": manual_checks,
    }
    return json.dumps(report, indent=2, ensure_ascii=False)
