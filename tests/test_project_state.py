import json
import os
import tempfile

from src.memory.project_state import ProjectStateStore, manage_web_project_action


class TestProjectStateMachine:
    def setup_method(self):
        self.tmp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.tmp_dir, "test_state.db")
        self.store = ProjectStateStore(db_path=self.db_path)

    def teardown_method(self):
        for ext in ("", "-wal", "-shm"):
            p = self.db_path + ext
            if os.path.exists(p):
                os.remove(p)
        os.rmdir(self.tmp_dir)

    def test_start_and_block_phase_skip(self):
        start_res = json.loads(
            manage_web_project_action(
                action="start",
                client_name="Clínica Norte",
                domain="clinicanorte.mx",
                stack="astro",
                state_store=self.store,
            )
        )
        assert start_res["project_slug"] == "cl-nica-norte" or start_res["client_name"] == "Clínica Norte"
        assert start_res["current_phase"] == 1
        assert start_res["ready_to_advance"] is False
        assert "web-discovery" in start_res["recommended_skills"]

        slug = start_res["project_slug"]

        # Attempt to skip Phase 1 without completing gates must be blocked
        blocked = json.loads(
            manage_web_project_action(action="advance", project_slug=slug, state_store=self.store)
        )
        assert blocked["advanced"] is False
        assert len(blocked["blocked_by"]) == 3

    def test_full_4_phase_progression_and_persistence(self):
        start_res = json.loads(
            manage_web_project_action(
                action="start",
                project_slug="acme-mx",
                client_name="Acme MX",
                stack="nextjs",
                state_store=self.store,
            )
        )
        assert start_res["current_phase"] == 1

        # Complete Phase 1
        manage_web_project_action(
            action="update",
            project_slug="acme-mx",
            gate_updates={
                "single_cta_defined": True,
                "offer_traffic_objections_defined": True,
                "brand_kit_ready": True,
            },
            state_store=self.store,
        )
        adv2 = json.loads(
            manage_web_project_action(action="advance", project_slug="acme-mx", state_store=self.store)
        )
        assert adv2["advanced"] is True
        assert adv2["current_phase"] == 2
        # Next.js stack should include shadcn in Phase 2 skills
        assert "shadcn" in adv2["project"]["recommended_skills"]

        # Re-open SQLite from scratch to verify persistence across sessions
        fresh_store = ProjectStateStore(db_path=self.db_path)
        status = json.loads(
            manage_web_project_action(action="status", project_slug="acme-mx", state_store=fresh_store)
        )
        assert status["current_phase"] == 2

        # Complete Phase 2 -> 3 -> 4 -> launched
        manage_web_project_action(
            action="update",
            project_slug="acme-mx",
            gate_updates={
                "wcag_tokens_verified": True,
                "cro_anatomy_h1_ok": True,
                "tracking_slots_ready": True,
                "ssot_and_headers_ready": True,
                "check_full_passed": True,
            },
            state_store=fresh_store,
        )
        assert json.loads(manage_web_project_action(action="advance", project_slug="acme-mx", state_store=fresh_store))["current_phase"] == 3

        manage_web_project_action(
            action="update",
            project_slug="acme-mx",
            gate_updates={
                "domain_strategy_confirmed": True,
                "dns_backup_saved": True,
                "mail_records_grey_cloud": True,
                "ssl_full_strict_https": True,
            },
            state_store=fresh_store,
        )
        assert json.loads(manage_web_project_action(action="advance", project_slug="acme-mx", state_store=fresh_store))["current_phase"] == 4

        manage_web_project_action(
            action="update",
            project_slug="acme-mx",
            gate_updates={
                "https_and_redirects_ok": True,
                "corporate_mail_verified": True,
                "cta_mobile_desktop_ok": True,
                "seo_legal_files_ok": True,
                "performance_validated": True,
            },
            state_store=fresh_store,
        )
        final_res = json.loads(
            manage_web_project_action(action="advance", project_slug="acme-mx", state_store=fresh_store)
        )
        assert final_res["advanced"] is True
        assert final_res["status"] == "launched"

        listed = json.loads(manage_web_project_action(action="list", state_store=fresh_store))
        assert listed["total"] == 1
        assert listed["projects"][0]["status"] == "launched"
