import json

from src.tools.golive_qa_tool import audit_golive_url


class TestGoLiveQaTool:
    def test_golive_qa_pass_complete_site(self):
        html_ok = """
        <!doctype html>
        <html>
          <head>
            <title>NextOneIT | Soluciones Tecnológicas</title>
            <meta name="description" content="Redes, cámaras y soporte empresarial." />
            <meta property="og:title" content="NextOneIT" />
            <meta property="og:image" content="https://nextoneit.mx/og-image.png" />
          </head>
          <body><h1>Un solo aliado para tu operación tecnológica</h1></body>
        </html>
        """
        sec_headers = {
            "strict-transport-security": "max-age=31536000; includeSubDomains; preload",
            "content-security-policy": "default-src 'self'",
            "x-content-type-options": "nosniff",
            "x-frame-options": "DENY",
            "referrer-policy": "strict-origin-when-cross-origin",
            "permissions-policy": "camera=()",
        }

        def fake_fetch(url: str, follow_redirects: bool = True):
            if url.startswith("http://"):
                return {"ok": False, "status": 301, "final_url": url, "headers": {"location": "https://nextoneit.mx/"}, "body": "", "error": ""}
            if url == "https://nextoneit.mx/":
                return {"ok": True, "status": 200, "final_url": url, "headers": sec_headers, "body": html_ok, "error": ""}
            return {"ok": True, "status": 200, "final_url": url, "headers": {}, "body": "ok", "error": ""}

        report = json.loads(audit_golive_url("nextoneit.mx", http_fetcher=fake_fetch))
        assert report["status"] == "PASS"
        assert report["failed_count"] == 0
        assert report["warnings_count"] == 0
        assert report["passed_count"] >= 9

    def test_golive_qa_flags_missing_privacy_and_multiple_h1(self):
        bad_html = "<html><head></head><body><h1>Uno</h1><h1>Dos</h1></body></html>"

        def fake_fetch(url: str, follow_redirects: bool = True):
            if url.startswith("http://"):
                return {"ok": True, "status": 200, "final_url": url, "headers": {}, "body": "", "error": ""}
            if url.endswith("/aviso-de-privacidad/"):
                return {"ok": False, "status": 404, "final_url": url, "headers": {}, "body": "", "error": "HTTP 404"}
            return {"ok": True, "status": 200, "final_url": url, "headers": {}, "body": bad_html, "error": ""}

        report = json.loads(audit_golive_url("https://demo.mx", http_fetcher=fake_fetch))
        assert report["status"] == "FAIL"
        assert any("Aviso de Privacidad" in f for f in report["failed_checks"])
        assert any("2 etiquetas <h1>" in f for f in report["failed_checks"])
