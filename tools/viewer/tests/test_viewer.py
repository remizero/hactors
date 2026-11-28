from pathlib import Path
import os
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
original_cwd = Path.cwd()
import wsgi
os.chdir(original_cwd)

class ViewerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert wsgi.app is not None
        cls.client = wsgi.app.test_client()

    def test_pages_and_styles(self):
        for url in ("/", "/?proyecto=hactors", "/?proyecto=hactors&documento=RFC-IM00001", "/static/viewer.css"):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)
        page = self.client.get("/?proyecto=hactors&documento=RFC-IM00001").get_data(as_text=True)
        self.assertIn("RFC-IM00001", page)
        self.assertNotIn("workflow_run", page)

    def test_post_is_not_a_legacy_write(self):
        self.assertEqual(self.client.post("/", data={"proyecto": "hactors"}).status_code, 400)

    def test_missing_selection_is_explicit(self):
        page = self.client.get("/?proyecto=missing").get_data(as_text=True)
        self.assertIn("El proyecto solicitado no existe", page)

    def test_external_root_is_rejected(self):
        from apps.hactors.modules.hactors.v1.view.controllers.Projects import Projects
        with patch.dict(os.environ, {"HACTORS_ROOT": "/tmp/other-hactors"}):
            with self.assertRaises(ValueError):
                Projects().load({})

    def test_markdown_html_is_escaped(self):
        from apps.hactors.modules.hactors.v1.view.controllers.Projects import MARKDOWN
        self.assertNotIn("<script>", MARKDOWN("<script>alert(1)</script>"))
        self.assertNotIn('href="javascript:', MARKDOWN("[enlace](javascript:alert(1))"))

    def test_requests_do_not_modify_project_files(self):
        root = ROOT.parents[1] / "projects"
        before = {str(p): p.read_bytes() for p in root.rglob("*") if p.is_file()}
        self.client.get("/?proyecto=hactors&documento=RFC-IM00001")
        self.client.get("/?proyecto=missing")
        after = {str(p): p.read_bytes() for p in root.rglob("*") if p.is_file()}
        self.assertEqual(before, after)

    def test_total_links_display_global_lists_in_central_panel(self):
        home = self.client.get("/").get_data(as_text=True)
        for key, label in (("projects", "Proyectos"), ("rfcs", "RFC"), ("problems", "Inconsistencias")):
            with self.subTest(key=key):
                self.assertIn(f'href="/?lista={key}"', home)
                page = self.client.get(f"/?lista={key}").get_data(as_text=True)
                self.assertIn(f'aria-label="Listado de {label}"', page)
                self.assertIn('aria-current="page"', page)
        page = self.client.get("/?lista=rfcs").get_data(as_text=True)
        self.assertIn('proyecto=hactors&amp;documento=RFC-IM00001', page)

    def test_future_collection_uses_generic_total_and_listing(self):
        from hactors_cli import QueryController
        original = QueryController._collections

        def with_extra(controller, projects, problems):
            return original(controller, projects, problems) + [{
                "key": "future", "label": "Nueva familia", "count": 1,
                "entries": [{"title": "Registro de ejemplo", "description": "Contenido nuevo",
                             "project": "", "rfc": "", "status": ""}],
            }]

        with patch.object(QueryController, "_collections", with_extra):
            page = self.client.get("/?lista=future").get_data(as_text=True)
        self.assertIn('href="/?lista=future"', page)
        self.assertIn('aria-label="Listado de Nueva familia"', page)
        self.assertIn("Registro de ejemplo", page)
