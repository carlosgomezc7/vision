import json
import os
import tempfile

from src.memory.vector_store import VisionMemoryStore
from src.tools.project_specs import create_landing_page_spec


class TestProjectSpecs:
    def setup_method(self):
        self.tmp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.tmp_dir, "test_specs.db")
        self.store = VisionMemoryStore(db_path=self.db_path)

    def teardown_method(self):
        for ext in ("", "-wal", "-shm"):
            p = self.db_path + ext
            if os.path.exists(p):
                os.remove(p)
        os.rmdir(self.tmp_dir)

    def test_create_landing_page_spec_astro_default(self):
        spec_str = create_landing_page_spec(
            company_name="Grupo Alfa",
            sections=["Hero", "Servicios", "Nosotros", "Testimonios", "Contacto"],
            cta_goal="Agendar una auditoría gratuita",
            style_adjectives=["moderno", "limpio", "elegante"],
            palette_hex=["#0B1F3B", "#005AD6", "#00D4FF"],
            typography=["Montserrat", "JetBrains Mono"],
            contact_channels=["WhatsApp", "Formulario /api/contacto"],
            traffic_source="Meta Ads",
            store=self.store,
        )
        spec = json.loads(spec_str)
        assert spec["client"] == "Grupo Alfa"
        assert spec["stack"] == "astro"
        assert "Landing Page" in spec["project_type"]
        assert "Navbar.astro" in spec["component_structure"]["Header"]["file"]
        assert "Hero.astro" in spec["component_structure"]["Hero"]["file"]
        assert "Footer.astro" in spec["component_structure"]["Footer"]["file"]
        assert spec["cro_and_performance_targets"]["lcp_target_ms"] == 1500
        assert spec["cro_and_performance_targets"]["h1_max_words"] == 10
        assert "Cloudflare Pages" in spec["tech_stack"]["hosting_target"]

        mem = self.store.query_memory("Grupo Alfa Landing", n_results=1)
        docs = mem.get("documents", [[]])[0]
        assert len(docs) == 1
        assert "Grupo Alfa" in docs[0]

    def test_create_landing_page_spec_nextjs_secondary(self):
        spec_str = create_landing_page_spec(
            company_name="Pastelería Dulce",
            stack="nextjs",
            store=self.store,
        )
        spec = json.loads(spec_str)
        assert spec["stack"] == "nextjs"
        assert "Header.tsx" in spec["component_structure"]["Header"]["file"]
        assert "Hero" in spec["required_sections"]
        assert len(spec["component_structure"]) >= 4
