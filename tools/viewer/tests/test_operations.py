import io
import re
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import wsgi
from hactors_cli import RfcController
from apps.hactors.modules.hactors.v1.view.controllers.Projects import Projects


class OperationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT.parents[1] / "specs", self.root / "specs")
        (self.root / "projects").mkdir()
        self.controller = RfcController(self.root)
        self.source = self.controller.create("demo", "IM", "Original")
        override = patch.object(Projects, "_root", return_value=self.root)
        override.start()
        self.addCleanup(override.stop)
        self.client = wsgi.app.test_client()
        self.url = f"/?proyecto=demo&documento={self.source.identity}"

    def form(self):
        page = self.client.get(self.url).get_data(as_text=True)
        return {name: re.search(rf'name="{name}" value="([^"]+)"', page)[1]
                for name in ("csrf", "revision")}

    def test_proposed_operations_and_approval(self):
        data = self.form()
        page = self.client.get(self.url).get_data(as_text=True)
        for label in ("Pasar a draft", "Aprobar RFC", "Sustituir RFC"):
            self.assertIn(label, page)
        response = self.client.post(self.url, data={**data, "target": "approved"})
        self.assertEqual(response.status_code, 303)
        page = self.client.get(response.location).get_data(as_text=True)
        self.assertIn("Estado actualizado a approved", page)
        self.assertNotIn('value="approved"', page)
        self.assertIn("**status:** approved", self.source.path.read_text())

    def test_wizard_and_cancel_do_not_modify_source(self):
        before = self.source.path.read_bytes()
        page = self.client.get(self.url + "&operacion=superseded").get_data(as_text=True)
        self.assertIn('type="file"', page)
        self.assertIn("Cancelar", page)
        self.client.get(self.url)
        self.assertEqual(before, self.source.path.read_bytes())

    def test_select_successor_and_accept(self):
        successor = self.controller.create("demo", "IM", "Sucesora", supersedes=self.source.identity)
        response = self.client.post(self.url, data={**self.form(), "target": "superseded",
            "successor_file": (io.BytesIO(successor.content.encode()), successor.path.name)},
            content_type="multipart/form-data")
        self.assertEqual(response.status_code, 303)
        self.assertIn("**status:** superseded", self.source.path.read_text())
        self.assertIn(f"**superseded_by:** {successor.identity}", self.source.path.read_text())

    def test_tampered_upload_missing_file_csrf_and_stale_revision_are_rejected(self):
        successor = self.controller.create("demo", "IM", "Sucesora", supersedes=self.source.identity)
        form = self.form()
        for data in ({**form, "target": "superseded"},
                     {**form, "csrf": "invalid", "target": "approved"},
                     {**form, "revision": "stale", "target": "approved"},
                     {**form, "target": "superseded", "successor_file":
                      (io.BytesIO((successor.content + "\nCambio externo").encode()), "sucesora.md")}):
            with self.subTest(target=data["target"]):
                self.assertEqual(self.client.post(self.url, data=data).status_code, 400)
                self.assertEqual(self.source.path.read_text(), self.source.content)

    def test_draft_shows_approval_and_supersession_and_rejects_stale_form(self):
        data = self.form()
        self.assertEqual(self.client.post(self.url, data={**data, "target": "draft"}).status_code, 303)
        page = self.client.get(self.url).get_data(as_text=True)
        self.assertIn('value="approved"', page)
        self.assertIn("Sustituir RFC", page)
        self.assertNotIn('value="draft"', page)
        self.assertEqual(self.client.post(self.url, data={**data, "target": "approved"}).status_code, 400)
        self.assertEqual(self.client.post(self.url, data={**self.form(), "target": "approved"}).status_code, 303)

    def test_draft_supersession_uses_same_successor_validation(self):
        self.controller.transition("demo", self.source.identity, "draft", actor="human")
        successor = self.controller.create("demo", "IM", "Sucesora", supersedes=self.source.identity)
        response = self.client.post(self.url, data={**self.form(), "target": "superseded",
            "successor_file": (io.BytesIO(successor.content.encode()), successor.path.name)},
            content_type="multipart/form-data")
        self.assertEqual(response.status_code, 303)
        self.assertIn("**status:** superseded", self.source.path.read_text())
