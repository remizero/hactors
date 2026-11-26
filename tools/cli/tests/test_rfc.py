from concurrent.futures import ProcessPoolExecutor
from contextlib import redirect_stdout, redirect_stderr
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest
import yaml
from unittest.mock import patch

from hactors_cli import RfcController, RfcError
from hactors_cli.cli import main


ROOT = Path(__file__).resolve().parents[3]


def parallel_create(root):
    return RfcController(root).create("demo", "IM", "Concurrencia").identity


class RfcTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT / "specs", self.root / "specs")
        (self.root / "projects").mkdir()
        self.controller = RfcController(self.root)

    def create(self, **kwargs):
        return self.controller.create("demo", "IM", "Inferencia local", **kwargs)

    def test_creation_uses_template_and_types_from_normative_sources(self):
        template = self.root / "specs/templates/RFC_TEMPLATE.md"
        template.write_text(template.read_text() + "\n## Nueva sección\n")
        vocabulary = self.root / "specs/ARTIFACTS.md"
        vocabulary.write_text(vocabulary.read_text().replace("- IM: implementation.", "- ZZ: experimental."))
        with self.assertRaises(RfcError):
            self.create()
        result = self.controller.create("demo", "ZZ", "Ejemplo")
        self.assertEqual(result.identity, "RFC-ZZ00001")
        self.assertIn("## Nueva sección", result.content)
        self.assertIn("- **status:** proposed", result.content)
        self.assertNotIn("<identificador>", result.content)
        self.assertNotIn("<Título>", result.content)

    def test_all_in_one_and_incremental_update(self):
        result = self.create(fields={"scope": "Local"}, sections={"Objetivos": "### G-01\n\nInferencia."})
        updated = self.controller.update("demo", result.identity,
            fields={"scope": "Local y aislado"}, sections={"Contexto": "Contexto nuevo."})
        self.assertEqual(result.path, updated.path)
        self.assertIn("- **scope:** Local y aislado", updated.content)
        self.assertIn("### G-01\n\nInferencia.", updated.content)
        self.assertIn("Contexto nuevo.", updated.content)
        self.assertEqual(updated.content, updated.path.read_text())

    def test_counters_are_independent_and_never_reuse_deleted_identity(self):
        first = self.create()
        first.path.unlink()
        self.assertEqual(self.create().identity, "RFC-IM00002")
        self.assertEqual(self.controller.create("demo", "FX", "Corrección").identity, "RFC-FX00001")
        self.assertEqual(self.controller.create("otro", "IM", "Otro").identity, "RFC-IM00001")

    def test_existing_documents_are_accounted_for(self):
        result = self.create()
        other = result.path.with_name("RFC-IM00042 — Importada.md")
        other.write_text("contenido importado")
        self.assertEqual(self.create().identity, "RFC-IM00043")

    def test_invalid_payload_does_not_reserve_identity(self):
        for kwargs in ({"fields": {"status": "approved"}},
                       {"fields": {"scope": "x\n- **status:** approved"}},
                       {"sections": {"Metadata": "injected"}},
                       {"sections": {"Contexto": "## Metadata\n"}},
                       {"sections": {"No existe": "x"}}):
            with self.subTest(kwargs=kwargs), self.assertRaises(RfcError):
                self.create(**kwargs)
        self.assertFalse((self.root / "projects/demo").exists())
        self.assertEqual(self.create().identity, "RFC-IM00001")

    def test_terminal_status_is_rejected_and_remembered(self):
        for terminal in ("approved", "superseded"):
            result = self.create()
            frozen = result.content.replace("**status:** proposed", f"**status:** {terminal}")
            result.path.write_text(frozen)
            with self.assertRaises(RfcError):
                self.controller.update("demo", result.identity, fields={"scope": "x"})
            self.assertEqual(result.path.read_text(), frozen)
            result.path.write_text(result.content)
            with self.assertRaises(RfcError):
                self.controller.update("demo", result.identity, fields={"scope": "x"})

    def test_failed_publication_consumes_reserved_identity(self):
        original = Path.open
        def failing_open(path, mode="r", *args, **kwargs):
            if mode == "x":
                raise OSError("Escritura fallida")
            return original(path, mode, *args, **kwargs)
        with patch.object(Path, "open", failing_open), self.assertRaises(OSError):
            self.create()
        self.assertEqual(self.create().identity, "RFC-IM00002")

    def test_parallel_processes_allocate_unique_identities(self):
        # Preparar directorios no es necesario, también se comprueba su carrera.
        with ProcessPoolExecutor(max_workers=4) as pool:
            identities = list(pool.map(parallel_create, [str(self.root)] * 12))
        self.assertEqual(len(set(identities)), 12)
        self.assertEqual(sorted(identities)[-1], "RFC-IM00012")

    def test_path_traversal_and_symlinks_are_rejected(self):
        with self.assertRaises(RfcError):
            self.controller.create("../escape", "IM", "Ejemplo")
        (self.root / "projects/demo").symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(RfcError):
            self.create()

    def test_unsafe_titles_are_rejected(self):
        for title in ("", "../escape", "a\nb", "a\\b", "a" * 200):
            with self.subTest(title=title), self.assertRaises(RfcError):
                self.controller.create("demo", "IM", title)

    def test_exhausted_and_corrupt_counters_do_not_create_documents(self):
        result = self.create()
        path = result.path.parent.parent / "project.yaml"
        state = yaml.safe_load(path.read_text())
        for value in (99999, "bad", -1):
            state["counters"]["rfc_im"] = value
            path.write_text(yaml.safe_dump(state))
            with self.assertRaises(RfcError):
                self.create()
        self.assertEqual(len(list(result.path.parent.glob("*.md"))), 1)

    def test_cli_json_data_and_files(self):
        data = self.root / "data.json"
        data.write_text(json.dumps({"metadata": {"scope": "Local"}}))
        section = self.root / "context.md"
        section.write_text("Contexto desde archivo.")
        out = io.StringIO()
        with redirect_stdout(out):
            code = main(["--root", str(self.root), "--json", "create-rfc",
                "--project", "demo", "--type", "IM", "--title", "Ejemplo",
                "--data", str(data), "--section-file", f"Contexto={section}"])
        self.assertEqual(code, 0)
        result = json.loads(out.getvalue())
        self.assertIn("Contexto desde archivo.", result["content"])
        self.assertIn("- **scope:** Local", result["content"])
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            code = main(["--root", str(self.root), "update-rfc", "--project", "demo",
                         "--rfc", result["identity"], "--field", "status=approved"])
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
