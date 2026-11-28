import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from hactors_cli import RfcController, RfcError
from hactors_cli.rfc_records import RfcRecords


ROOT = Path(__file__).resolve().parents[3]


class RecordTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT / "specs", self.root / "specs")
        (self.root / "projects").mkdir()
        self.controller = RfcController(self.root)
        self.first = self.controller.create("demo", "IM", "Primera")
        self.project = self.first.path.parent.parent

    def record(self, identity):
        return self.project / f".hactors/rfcs/{identity}.json"

    def legacy(self):
        records = {p.stem: json.loads(p.read_text()) for p in (self.project / ".hactors/rfcs").glob("*.json")}
        for value in records.values():
            value.pop("rfc_ref")
        path = self.project / ".hactors/rfc-state.json"
        path.write_text(json.dumps({"observed": records}))
        return path, records

    def test_direct_lookup_does_not_load_unrelated_records(self):
        second = self.controller.create("demo", "IM", "Segunda")
        self.record(second.identity).write_text("invalid JSON")
        original = Path.read_text
        reads = []
        def tracked(path, *args, **kwargs):
            reads.append(path)
            return original(path, *args, **kwargs)
        with patch.object(Path, "read_text", tracked):
            self.controller.transition_options("demo", self.first.identity)
            self.controller.update("demo", self.first.identity, fields={"scope": "Nuevo"})
        self.assertNotIn(self.record(second.identity), reads)
        self.assertFalse((self.project / ".hactors/rfc-state.json").exists())

    def test_migration_preserves_terminal_states_hashes_history_and_deleted_records(self):
        second = self.controller.create("demo", "IM", "Segunda")
        self.controller.transition("demo", self.first.identity, "approved", actor="human")
        second.path.unlink()
        legacy, before = self.legacy()
        for identity in before:
            self.record(identity).unlink()
        self.controller.migrate_records("demo")
        self.assertFalse(legacy.exists())
        for identity, value in before.items():
            self.assertEqual(json.loads(self.record(identity).read_text()), {**value, "rfc_ref": identity})
        self.assertEqual(self.controller.transition_options("demo", self.first.identity)["targets"], [])

    def test_partial_migration_can_resume(self):
        second = self.controller.create("demo", "IM", "Segunda")
        legacy, before = self.legacy()
        for identity in before:
            self.record(identity).unlink()
        original = RfcRecords.save
        calls = []
        def interrupted(records, identity):
            calls.append(identity)
            if len(calls) == 2:
                raise OSError("Interrupción simulada")
            return original(records, identity)
        with patch.object(RfcRecords, "save", interrupted), self.assertRaises(OSError):
            self.controller.migrate_records("demo")
        self.assertTrue(legacy.exists())
        self.assertEqual(len(list((self.project / ".hactors/rfcs").glob("*.json"))), 1)
        self.controller.migrate_records("demo")
        self.assertFalse(legacy.exists())
        self.assertEqual(json.loads(self.record(second.identity).read_text())["history"], before[second.identity]["history"])

    def test_conflict_is_not_silently_overwritten(self):
        legacy, _ = self.legacy()
        value = json.loads(self.record(self.first.identity).read_text())
        value["status"] = "approved"
        self.record(self.first.identity).write_text(json.dumps(value))
        with self.assertRaises(RfcError):
            self.controller.migrate_records("demo")
        self.assertTrue(legacy.exists())
        self.assertEqual(json.loads(self.record(self.first.identity).read_text()), value)

    def test_reference_mismatch_and_symlinks_are_rejected(self):
        path = self.record(self.first.identity)
        original = path.read_text()
        value = json.loads(original)
        value["rfc_ref"] = "RFC-IM99999"
        path.write_text(json.dumps(value))
        with self.assertRaises(ValueError):
            self.controller.transition_options("demo", self.first.identity)
        path.unlink()
        outside = self.root / "external.json"
        outside.write_text(original)
        path.symlink_to(outside)
        with self.assertRaises(ValueError):
            self.controller.transition_options("demo", self.first.identity)

    def test_title_change_does_not_change_record_identity(self):
        renamed = self.first.path.with_name(self.first.path.name.replace("Primera", "Nuevo título"))
        renamed.write_text(self.first.content.replace("Primera", "Nuevo título", 1))
        self.first.path.unlink()
        self.controller.update("demo", self.first.identity, fields={"scope": "Nuevo"})
        self.assertTrue(self.record(self.first.identity).exists())
        self.assertEqual(len(list((self.project / ".hactors/rfcs").glob("*.json"))), 1)
