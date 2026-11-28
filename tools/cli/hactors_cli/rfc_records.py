"""Control por identidad: las operaciones cargan únicamente los registros usados."""

from collections.abc import MutableMapping
import json
import re

from .storage import atomic_write


class RfcRecords(MutableMapping):
    def __init__(self, project, statuses):
        self.project = project
        self.directory = project / ".hactors/rfcs"
        if self.directory.is_symlink():
            raise ValueError("El directorio de registros no puede ser un enlace simbólico.")
        self.statuses = statuses
        self.cache = {}

    def path(self, identity):
        if not isinstance(identity, str) or not re.fullmatch(r"RFC-[A-Z]+[0-9]{5}", identity):
            raise ValueError("Identidad inválida para un registro RFC.")
        path = self.directory / f"{identity}.json"
        if path.is_symlink():
            raise ValueError("El registro RFC no puede ser un enlace simbólico.")
        return path

    def validate(self, identity, record):
        if not isinstance(record, dict) or record.get("rfc_ref") != identity:
            raise ValueError("La referencia del registro no corresponde con su identidad.")
        if (not isinstance(record.get("status"), str) or record.get("status") not in self.statuses
            or not isinstance(record.get("history", []), list)
            or not all(isinstance(event, dict) for event in record.get("history", []))):
            raise ValueError("Registro de estados observados inválido.")
        if "sha256" in record and (not isinstance(record["sha256"], str)
                                   or not re.fullmatch(r"[0-9a-f]{64}", record["sha256"])):
            raise ValueError("Hash del registro RFC inválido.")

    def __getitem__(self, identity):
        path = self.path(identity)
        if identity not in self.cache:
            if not path.exists():
                raise KeyError(identity)
            record = json.loads(path.read_text(encoding="utf-8"))
            self.validate(identity, record)
            self.cache[identity] = record
        return self.cache[identity]

    def __setitem__(self, identity, record):
        self.path(identity)
        record["rfc_ref"] = identity
        self.cache[identity] = record

    def __delitem__(self, identity):
        raise ValueError("Los registros de control no se eliminan desde esta API.")

    def __iter__(self):
        return iter(path.stem for path in self.directory.glob("*.json"))

    def __len__(self):
        return sum(1 for _ in self)

    def save(self, identity):
        record = self[identity]
        self.validate(identity, record)
        self.directory.mkdir(exist_ok=True)
        atomic_write(self.path(identity), json.dumps(record, ensure_ascii=False, indent=2) + "\n")

    def migrate(self, manifest, manifest_path, save_manifest):
        """Bajo bloqueo de proyecto; reanudable si una escritura es interrumpida."""
        legacy = self.project / ".hactors/rfc-state.json"
        if legacy.is_symlink():
            raise ValueError("El registro anterior no puede ser un enlace simbólico.")
        if not legacy.exists():
            return
        state = json.loads(legacy.read_text(encoding="utf-8"))
        if (not isinstance(state, dict) or set(state) not in ({"observed"}, {"observed", "counters"})
            or not isinstance(state["observed"], dict) or not isinstance(state.get("counters", {}), dict)):
            raise ValueError("Registro anterior inválido.")
        pending = {}
        for identity, record in state["observed"].items():
            path = self.path(identity)
            if not isinstance(record, dict):
                raise ValueError("Registro anterior inválido.")
            if record.get("rfc_ref", identity) != identity:
                raise ValueError("Referencia anterior incoherente.")
            converted = {**record, "rfc_ref": identity}
            self.validate(identity, converted)
            if path.exists() and self[identity] != converted:
                raise ValueError(f"Conflicto entre el registro anterior y el individual: {identity}")
            pending[identity] = converted
        for kind, value in state.get("counters", {}).items():
            if not isinstance(kind, str) or type(value) is not int or not 0 <= value <= 99999:
                raise ValueError("Contador anterior inválido.")
            key = f"rfc_{kind.lower()}"
            manifest["counters"][key] = max(manifest["counters"].get(key, 0), value)
        if state.get("counters"):
            save_manifest(manifest_path, manifest)
        for identity, record in pending.items():
            self[identity] = record
            self.save(identity)
        # Solo se retira la fuente anterior tras persistir y comprobar todo.
        for identity, record in pending.items():
            if json.loads(self.path(identity).read_text(encoding="utf-8")) != record:
                raise ValueError("No se pudo comprobar el registro migrado.")
        legacy.unlink()
