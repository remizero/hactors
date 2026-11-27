from concurrent.futures import ProcessPoolExecutor
from contextlib import redirect_stdout
from datetime import datetime, timezone
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest

import yaml

from hactors_cli import ProjectController, ProjectError, RfcController, RfcError
from hactors_cli.cli import main


ROOT = Path(__file__).resolve().parents[3]


def competing_project(root):
    try:
        ProjectController(root).create("demo")
        return True
    except ProjectError:
        return False


class ProjectTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT / "specs", self.root / "specs")
        (self.root / "projects").mkdir()
        self.controller = ProjectController(self.root)

    def test_manifest_fields_unicode_and_utc(self):
        before = datetime.now(timezone.utc).replace(microsecond=0)
        result = self.controller.create("demo", "Descripción: proyecto\nsegunda línea")
        data = yaml.safe_load(result.content)
        self.assertEqual(set(data), {"name", "description", "created_at", "counters"})
        self.assertEqual(data["name"], "demo")
        self.assertEqual(data["description"], "Descripción: proyecto\nsegunda línea")
        self.assertGreaterEqual(datetime.fromisoformat(data["created_at"].replace("Z", "+00:00")), before)
        self.assertTrue(data["created_at"].endswith("Z"))
        self.assertTrue(all(value == 0 for value in data["counters"].values()))
        self.assertIn("rfc_fx", data["counters"])
        self.assertIn("rfc_im", data["counters"])
        self.assertNotIn("test", data["counters"])

    def test_existing_project_is_not_overwritten(self):
        first = self.controller.create("demo", "Original")
        with self.assertRaises(ProjectError):
            self.controller.create("demo", "Reemplazo")
        self.assertEqual(first.path.read_text(), first.content)

    def test_explicit_and_implicit_creation_initialize_only_agreed_directories(self):
        explicit = self.controller.create("explicit").path.parent
        RfcController(self.root).create("implicit", "IM", "Ejemplo")
        implicit = self.root / "projects/implicit"
        for project in (explicit, implicit):
            self.assertEqual(
                {entry.name for entry in project.iterdir() if entry.is_dir()},
                {"rfcs", "instances", "standards", ".hactors"},
            )

    def test_implicit_initialization_rejects_directory_symlink(self):
        project = self.root / "projects/demo"
        project.mkdir()
        (project / "instances").symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(RfcError):
            RfcController(self.root).create("demo", "IM", "Ejemplo")
        self.assertFalse((project / "project.yaml").exists())

    def test_existing_unmanaged_directory_is_not_adopted_by_create(self):
        path = self.root / "projects/demo"
        path.mkdir()
        (path / "file.txt").write_text("No modificar")
        with self.assertRaises(ProjectError):
            self.controller.create("demo")
        self.assertEqual(list(path.iterdir()), [path / "file.txt"])

    def test_parallel_creation_has_one_winner(self):
        with ProcessPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(competing_project, [str(self.root)] * 8))
        self.assertEqual(sum(results), 1)
        ProjectController.load(self.root / "projects/demo/project.yaml", "demo")

    def test_invalid_names_and_symlinks(self):
        for name in ("", "..", "../escape", "/tmp/escape", "a/b"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.controller.create(name)
        (self.root / "projects/demo").symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(ValueError):
            self.controller.create("demo")

    def test_rfc_reserves_manifest_counter_and_preserves_other_data(self):
        result = self.controller.create("demo", "Proyecto de prueba")
        data = yaml.safe_load(result.content)
        data["counters"]["rfc_im"] = 22
        data["custom"] = {"owner": "equipo"}
        ProjectController.save(result.path, data)
        rfc = RfcController(self.root).create("demo", "IM", "Ejemplo")
        self.assertEqual(rfc.identity, "RFC-IM00023")
        after = yaml.safe_load(result.path.read_text())
        self.assertEqual(after["counters"]["rfc_im"], 23)
        for key in ("created_at", "description", "custom"):
            self.assertEqual(after[key], data[key])
        state = json.loads((result.path.parent / ".hactors/rfc-state.json").read_text())
        self.assertNotIn("counters", state)

    def test_old_counters_migrate_using_maximum_then_disappear(self):
        result = self.controller.create("demo")
        data = yaml.safe_load(result.content)
        data["counters"]["rfc_im"] = 30
        ProjectController.save(result.path, data)
        state_path = result.path.parent / ".hactors/rfc-state.json"
        state_path.write_text(json.dumps({"counters": {"IM": 12, "FX": 40}, "observed": {}}))
        rfc = RfcController(self.root).create("demo", "FX", "Migración")
        self.assertEqual(rfc.identity, "RFC-FX00041")
        after = yaml.safe_load(result.path.read_text())
        self.assertEqual(after["counters"]["rfc_im"], 30)
        self.assertNotIn("counters", json.loads(state_path.read_text()))

    def test_legacy_project_without_manifest_is_migrated(self):
        path = self.root / "projects/demo/.hactors"
        path.mkdir(parents=True)
        state_path = path / "rfc-state.json"
        state_path.write_text(json.dumps({"counters": {"IM": 70}, "observed": {}}))
        rfc = RfcController(self.root).create("demo", "IM", "Migración")
        self.assertEqual(rfc.identity, "RFC-IM00071")
        self.assertTrue((path.parent / "project.yaml").is_file())

    def test_malformed_manifests_are_not_repaired_or_overwritten(self):
        result = self.controller.create("demo")
        for content in ("name: demo\nname: other\n", "[]", "name: [", result.content.replace("rfc_im: 0", "rfc_im: true")):
            result.path.write_text(content)
            with self.subTest(content=content), self.assertRaises(RfcError):
                RfcController(self.root).create("demo", "IM", "Ejemplo")
            self.assertEqual(result.path.read_text(), content)

    def test_cli_create_project_json(self):
        output = io.StringIO()
        with redirect_stdout(output):
            code = main(["--root", str(self.root), "--json", "create-project", "--name", "demo",
                         "--description", "Prueba CLI"])
        self.assertEqual(code, 0)
        result = json.loads(output.getvalue())
        self.assertEqual(result["identity"], "demo")
        self.assertEqual(yaml.safe_load(result["content"])["description"], "Prueba CLI")
