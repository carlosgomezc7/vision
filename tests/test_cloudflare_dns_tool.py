import json
import os
import shutil
import tempfile

from src.tools.cloudflare_dns_tool import audit_domain_dns_records


class TestCloudflareDnsTool:
    def setup_method(self):
        self.tmp_dir = tempfile.mkdtemp()

    def teardown_method(self):
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_case_b_existing_domain_with_corporate_mail_and_backup(self):
        def fake_doh(name: str, rtype: str):
            if name == "ejemplo.mx" and rtype == "A":
                return {"Answer": [{"name": "ejemplo.mx", "type": 1, "TTL": 300, "data": "104.21.1.1"}]}
            if name == "ejemplo.mx" and rtype == "MX":
                return {"Answer": [{"name": "ejemplo.mx", "type": 15, "TTL": 300, "data": "10 aspmx.l.google.com."}]}
            if name == "ejemplo.mx" and rtype == "TXT":
                return {"Answer": [{"name": "ejemplo.mx", "type": 16, "TTL": 300, "data": '"v=spf1 include:_spf.google.com ~all"'}]}
            if name == "ejemplo.mx" and rtype == "NS":
                return {"Answer": [{"name": "ejemplo.mx", "type": 2, "TTL": 300, "data": "ns1.oldregistrar.com."}]}
            if name == "_dmarc.ejemplo.mx" and rtype == "TXT":
                return {"Answer": [{"name": "_dmarc.ejemplo.mx", "type": 16, "TTL": 300, "data": '"v=DMARC1; p=quarantine;"'}]}
            return {"Answer": []}

        raw = audit_domain_dns_records(
            "https://www.ejemplo.mx/contacto",
            save_backup=True,
            backup_dir=self.tmp_dir,
            doh_fetcher=fake_doh,
        )
        report = json.loads(raw)

        assert report["domain"] == "ejemplo.mx"
        assert report["case"] == "CASO_B_MIGRACION_CLOUDFLARE_SIN_CAIDAS"
        assert report["uses_cloudflare_ns"] is False
        assert report["email_protection"]["has_corporate_mail_mx"] is True
        assert report["email_protection"]["has_spf"] is True
        assert report["email_protection"]["has_dmarc"] is True
        assert report["backup_file"] and os.path.exists(report["backup_file"])

    def test_case_a_unregistered_or_empty_domain(self):
        def empty_doh(_name: str, _rtype: str):
            return {"Answer": []}

        raw = audit_domain_dns_records(
            "nuevo-negocio.mx",
            save_backup=True,
            backup_dir=self.tmp_dir,
            doh_fetcher=empty_doh,
        )
        report = json.loads(raw)
        assert report["case"] == "CASO_A_SIN_DOMINIO_O_SIN_DNS"
        assert report["backup_file"] == ""
