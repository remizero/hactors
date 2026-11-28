from concurrent.futures import ProcessPoolExecutor
from contextlib import redirect_stdout, redirect_stderr
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from hactors_cli import QueryController, RfcController, RfcError
from hactors_cli.cli import main


ROOT = Path(__file__).resolve().parents[3]


def competing_transition(arguments):
    root, identity = arguments
    try:
        RfcController(root).transition("demo", identity, "approved", actor="human")
        return True
    except RfcError:
        return False


class LifecycleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT / "specs", self.root / "specs")
        (self.root / "projects").mkdir()
        self.controller = RfcController(self.root)

    def create(self, **options):
        return self.controller.create("demo", "IM", "Ejemplo", **options)

    def test_initial_states_by_declared_actor(self):
        self.assertIn("**status:** proposed", self.create().content)
        for status in ("proposed", "draft", "approved"):
            self.assertIn(f"**status:** {status}", self.create(actor="human", status=status).content)
        for actor, status in (("agent", "draft"), ("agent", "approved"), ("human", "superseded"), ("tool", "proposed")):
            with self.subTest(actor=actor, status=status), self.assertRaises(RfcError):
                self.create(actor=actor, status=status)

    def test_operation_query_is_read_only_and_stale_form_is_rejected(self):
        source = self.create()
        before = {str(p): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        options = self.controller.transition_options("demo", source.identity)
        self.assertEqual(options["targets"], ["draft", "approved", "superseded"])
        self.assertEqual(before, {str(p): p.read_bytes() for p in self.root.rglob("*") if p.is_file()})
        self.controller.update("demo", source.identity, fields={"scope": "Nuevo alcance"})
        with self.assertRaises(RfcError):
            self.controller.transition("demo", source.identity, "approved", actor="human", expected_revision=options["revision"])

    def test_agent_cannot_transition_and_failure_preserves_source_and_counters(self):
        result = self.create()
        manifest = result.path.parent.parent / "project.yaml"
        before = manifest.read_bytes()
        for actor in ("agent", "tool"):
            with self.assertRaises(RfcError):
                self.controller.transition("demo", result.identity, "approved", actor=actor)
        self.assertEqual(manifest.read_bytes(), before)
        self.assertEqual(result.path.read_text(), result.content)

    def test_draft_allows_approval_without_backward_transition_or_content_update(self):
        result = self.create()
        draft = self.controller.transition("demo", result.identity, "draft", actor="human")
        self.assertIn("**status:** draft", draft.content)
        self.assertEqual(QueryController(self.root).load("demo", result.identity)["document"]["metadata"]["status"], "draft")
        for target in ("proposed", "draft", "superseded"):
            with self.assertRaises(RfcError):
                self.controller.transition("demo", result.identity, target, actor="human")
        with self.assertRaises(RfcError):
            self.controller.update("demo", result.identity, fields={"scope": "Cambio"})
        self.assertEqual(self.controller.transition_options("demo", result.identity)["targets"], ["approved", "superseded"])
        approved = self.controller.transition("demo", result.identity, "approved", actor="human")
        self.assertIn("**status:** approved", approved.content)
        state = json.loads((result.path.parent.parent / f".hactors/rfcs/{result.identity}.json").read_text())
        self.assertEqual(state["history"][-1]["from"], "draft")

    def test_draft_can_be_superseded_and_cannot_be_reverted_manually(self):
        source = self.create()
        self.controller.transition("demo", source.identity, "draft", actor="human")
        successor = self.create(supersedes=source.identity)
        source.path.write_text(source.content)
        self.assertEqual(self.controller.transition_options("demo", source.identity)["targets"], [])
        with self.assertRaises(RfcError):
            self.controller.transition("demo", source.identity, "approved", actor="human")
        source.path.write_text(source.content.replace("**status:** proposed", "**status:** draft"))
        changed = self.controller.transition("demo", source.identity, "superseded", actor="human", superseded_by=successor.identity)
        self.assertIn("**status:** superseded", changed.content)

    def test_approval_preserves_body_and_history_survives_content_update(self):
        result = self.create(sections={"Contexto": "```text\n- **status:** proposed\n```"})
        result = self.controller.update("demo", result.identity, fields={"scope": "Alcance"})
        approved = self.controller.transition("demo", result.identity, "approved", actor="human")
        self.assertEqual(approved.content, result.content.replace("- **status:** proposed", "- **status:** approved", 1))
        state = json.loads((result.path.parent.parent / f".hactors/rfcs/{result.identity}.json").read_text())
        history = state["history"]
        self.assertEqual([event["to"] for event in history], ["proposed", "approved"])
        self.assertEqual(history[-1]["actor"], "human")
        result.path.write_text(result.content)
        with self.assertRaises(RfcError):
            self.controller.transition("demo", result.identity, "draft", actor="human")

    def test_supersession_assigns_reference_and_requires_reciprocal_successor(self):
        predecessor = self.create()
        successor = self.create(supersedes=predecessor.identity)
        original_successor = successor.path.read_bytes()
        result = self.controller.transition("demo", predecessor.identity, "superseded", actor="human", superseded_by=successor.identity)
        self.assertIn(f"**superseded_by:** {successor.identity}", result.content)
        self.assertIn("**status:** superseded", result.content)
        self.assertEqual(original_successor, successor.path.read_bytes())
        with self.assertRaises(RfcError):
            self.controller.update("demo", predecessor.identity, fields={"scope": "Cambio"})

    def test_preassigned_reference_is_accepted(self):
        predecessor = self.create()
        successor = self.create(supersedes=predecessor.identity)
        predecessor.path.write_text(predecessor.content.replace("- **superseded_by:**", f"- **superseded_by:** {successor.identity}"))
        result = self.controller.transition("demo", predecessor.identity, "superseded", actor="human")
        self.assertIn("**status:** superseded", result.content)

    def test_empty_null_self_and_missing_successors_are_rejected(self):
        source = self.create()
        for value in (None, "", "null", "NULL", "~", source.identity, "RFC-IM99999", "../escape"):
            with self.subTest(value=value), self.assertRaises(RfcError):
                self.controller.transition("demo", source.identity, "superseded", actor="human", superseded_by=value)
            self.assertEqual(source.path.read_text(), source.content)

    def test_null_metadata_is_not_a_successor(self):
        for value in ("null", "None", "~"):
            source = self.create()
            source.path.write_text(source.content.replace("- **superseded_by:**", f"- **superseded_by:** {value}"))
            with self.assertRaises(RfcError):
                self.controller.transition("demo", source.identity, "superseded", actor="human")

    def test_invalid_successor_structure_and_reciprocity_are_rejected(self):
        source = self.create()
        successor = self.create(supersedes=source.identity)
        variants = [
            successor.content.replace("## Objetivos", "## Otra sección"),
            successor.content.replace("- **type:** IM", "- **type:** FX"),
            successor.content.replace("- **date:** ", "- **date:** invalid-"),
            successor.content.replace(f"**supersedes:** {source.identity}", "**supersedes:**"),
            successor.content.replace("**status:** proposed", "**status:** superseded"),
            successor.content.replace("## Contexto", "## Contexto\n\n## Metadata"),
        ]
        for content in variants:
            successor.path.write_text(content)
            with self.subTest(content=content), self.assertRaises(RfcError):
                self.controller.transition("demo", source.identity, "superseded", actor="human", superseded_by=successor.identity)
            self.assertEqual(source.path.read_text(), source.content)

    def test_frozen_successor_can_be_referenced_without_modification(self):
        source = self.create()
        successor = self.create(actor="human", status="approved", supersedes=source.identity)
        self.controller.transition("demo", source.identity, "superseded", actor="human", superseded_by=successor.identity)
        self.assertEqual(successor.path.read_text(), successor.content)

    def test_external_document_can_transition_after_structural_validation(self):
        source = self.create()
        state_path = source.path.parent.parent / f".hactors/rfcs/{source.identity}.json"
        state_path.unlink()
        self.assertIn("**status:** approved", self.controller.transition("demo", source.identity, "approved", actor="human").content)

    def test_parallel_approval_has_exactly_one_winner(self):
        source = self.create()
        with ProcessPoolExecutor(max_workers=3) as pool:
            results = list(pool.map(competing_transition, [(str(self.root), source.identity)] * 6))
        self.assertEqual(sum(results), 1)

    def test_external_terminal_state_is_remembered_on_rejected_transition(self):
        source = self.create()
        source.path.write_text(source.content.replace("**status:** proposed", "**status:** approved"))
        with self.assertRaises(RfcError):
            self.controller.transition("demo", source.identity, "draft", actor="human")
        source.path.write_text(source.content)
        with self.assertRaises(RfcError):
            self.controller.transition("demo", source.identity, "draft", actor="human")

    def test_transition_does_not_create_missing_projects(self):
        with self.assertRaises(RfcError):
            self.controller.transition("missing", "RFC-IM00001", "approved", actor="human")
        self.assertEqual(list((self.root / "projects").iterdir()), [])

    def test_cli_creation_and_transition(self):
        out, errors = io.StringIO(), io.StringIO()
        common = ["--root", str(self.root), "--json"]
        with redirect_stdout(out):
            self.assertEqual(main(common + ["create-rfc", "--project", "demo", "--type", "IM", "--title", "Humana", "--actor", "human", "--status", "proposed"]), 0)
        identity = json.loads(out.getvalue())["identity"]
        with redirect_stderr(errors):
            self.assertEqual(main(common + ["transition-rfc", "--project", "demo", "--rfc", identity, "--to", "approved", "--actor", "agent"]), 1)
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(main(common + ["transition-rfc", "--project", "demo", "--rfc", identity, "--to", "approved", "--actor", "human"]), 0)
        self.assertIn("**status:** approved", json.loads(out.getvalue())["content"])

    def test_duplicate_or_symlink_successor_is_rejected(self):
        source = self.create()
        successor = self.create(supersedes=source.identity)
        duplicate = successor.path.with_name(successor.path.name.replace("Ejemplo", "Duplicada"))
        duplicate.write_text(successor.content)
        with self.assertRaises(RfcError):
            self.controller.transition("demo", source.identity, "superseded", actor="human", superseded_by=successor.identity)
        duplicate.unlink()
        copy = self.root / "outside.md"
        copy.write_text(successor.content)
        successor.path.unlink()
        successor.path.symlink_to(copy)
        with self.assertRaises(RfcError):
            self.controller.transition("demo", source.identity, "superseded", actor="human", superseded_by=successor.identity)
        self.assertEqual(source.path.read_text(), source.content)

    def test_corrupt_history_is_rejected_before_state_change(self):
        source = self.create()
        state_path = source.path.parent.parent / f".hactors/rfcs/{source.identity}.json"
        state = json.loads(state_path.read_text())
        state["history"] = "invalid"
        state_path.write_text(json.dumps(state))
        with self.assertRaises(RfcError):
            self.controller.transition("demo", source.identity, "approved", actor="human")
        self.assertEqual(source.path.read_text(), source.content)

    def test_source_must_be_valid_and_reference_cannot_be_used_for_approval(self):
        source = self.create()
        source.path.write_text(source.content.replace("## Contexto", "## Sección desconocida"))
        with self.assertRaises(RfcError):
            self.controller.transition("demo", source.identity, "approved", actor="human")
        source.path.write_text(source.content)
        with self.assertRaises(RfcError):
            self.controller.transition("demo", source.identity, "approved", actor="human", superseded_by="RFC-IM99999")
        self.assertEqual(source.path.read_text(), source.content)
