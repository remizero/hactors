from pathlib import Path
import shutil
import tempfile
import unittest

from hactors_cli import ProjectController, QueryController, RfcController


ROOT = Path(__file__).resolve().parents[3]


class QueryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT / "specs", self.root / "specs")
        (self.root / "projects").mkdir()
        self.query = QueryController(self.root)

    def test_empty_root_and_unknown_selection_do_not_write(self):
        result = self.query.load("missing", "RFC-IM00001")
        self.assertEqual(result["counts"]["projects"], 0)
        self.assertEqual(len(result["problems"]), 2)
        self.assertEqual(list((self.root / "projects").iterdir()), [])

    def test_read_created_project_and_rfc_without_changing_files(self):
        result = RfcController(self.root).create("demo", "IM", "Ejemplo")
        before = {str(p): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        model = self.query.load("demo", result.identity)
        self.assertEqual(model["document"]["content"], result.content)
        self.assertEqual(model["counts"], {"projects": 1, "rfcs": 1, "problems": 0})
        after = {str(p): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        self.assertEqual(before, after)

    def test_broken_project_and_rfc_remain_visible_as_problems(self):
        result = RfcController(self.root).create("demo", "IM", "Ejemplo")
        result.path.write_text("Encabezado incompatible")
        broken = self.root / "projects/broken"
        broken.mkdir()
        model = self.query.load("demo")
        self.assertEqual(model["counts"]["projects"], 2)
        self.assertEqual(model["counts"]["problems"], 2)
        self.assertEqual(model["selected"]["rfcs"], [])

    def test_symlink_does_not_expose_other_directory(self):
        (self.root / "projects/outside").symlink_to(self.root, target_is_directory=True)
        model = self.query.load("outside")
        self.assertEqual(model["selected"]["rfcs"], [])
        self.assertTrue(model["selected"]["problems"])
        self.assertIsNone(self.query.load("../specs")["selected"])

    def test_ambiguous_rfc_is_not_selected(self):
        result = RfcController(self.root).create("demo", "IM", "Ejemplo")
        duplicate = result.path.with_name(result.path.name.replace("Ejemplo", "Duplicada"))
        duplicate.write_text(result.content.replace("Ejemplo", "Duplicada"))
        model = self.query.load("demo", result.identity)
        self.assertIsNone(model["document"])
        self.assertIn("Identidad duplicada", model["selected"]["problems"][0])

    def test_global_lists_keep_project_context_and_match_totals(self):
        for project in ("first", "second"):
            RfcController(self.root).create(project, "IM", "Misma identidad local")
        (self.root / "projects/broken").mkdir()
        for key in ("projects", "rfcs", "problems"):
            with self.subTest(key=key):
                model = self.query.load(collection=key)
                self.assertEqual(model["listing"]["count"], model["counts"][key])
                self.assertEqual(len(model["listing"]["entries"]), model["counts"][key])
        entries = self.query.load(collection="rfcs")["listing"]["entries"]
        self.assertEqual({entry["project"] for entry in entries}, {"first", "second"})
        self.assertEqual({entry["rfc"] for entry in entries}, {"RFC-IM00001"})
        self.assertEqual(self.query.load(collection="problems")["listing"]["entries"][0]["project"], "broken")

    def test_unknown_collection_is_reported(self):
        result = self.query.load(collection="unknown")
        self.assertIsNone(result["listing"])
        self.assertEqual(result["counts"]["problems"], 1)
        self.assertIn("La categoría solicitada no existe.", result["problems"])
