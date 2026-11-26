"""API de aplicación reutilizable sin dependencias de terminal ni HTTP."""

from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date
import hashlib
import json
from pathlib import Path
import re

from .project import ProjectController
from .storage import atomic_write


class RfcError(ValueError):
    """Solicitud inválida o almacenamiento inconsistente."""


@dataclass(frozen=True)
class RfcResult:
    identity: str
    path: Path
    content: str


def metadata(text):
    block = text.split("## Metadata\n", 1)
    if len(block) != 2:
        raise RfcError("Falta la sección Metadata.")
    block = block[1].split("\n## ", 1)[0]
    pairs = re.findall(r"^- \*\*([a-z_]+):\*\* *(.*)$", block, re.M)
    if len(dict(pairs)) != len(pairs):
        raise RfcError("Hay campos de metadata duplicados.")
    return dict(pairs)


class RfcController:
    def __init__(self, root):
        self.root = Path(root).resolve()

    def _template(self):
        path = self.root / "specs/templates/RFC_TEMPLATE.md"
        if not path.is_file():
            raise RfcError(f"No existe la plantilla: {path}")
        text = path.read_text(encoding="utf-8")
        if not text.startswith("# RFC-<TIPO><nnnnn> — <Título>\n"):
            raise RfcError("El encabezado de la plantilla no es compatible.")
        metadata(text)
        return text

    @contextmanager
    def _storage(self, project):
        controller = ProjectController(self.root)
        try:
            with controller.locked(project) as path:
                state_path = path / ".hactors/rfc-state.json"
                if state_path.is_symlink():
                    raise RfcError("El registro no puede ser un enlace simbólico.")
                state = json.loads(state_path.read_text()) if state_path.exists() else {"observed": {}}
                if not isinstance(state, dict) or set(state) not in (
                    {"observed"}, {"counters", "observed"}
                ) or not all(isinstance(value, dict) for value in state.values()):
                    raise RfcError("Registro de identidades inválido.")
                manifest = controller.ensure_locked(path)
                manifest_path = path / "project.yaml"
                if "counters" in state:
                    for kind, value in state["counters"].items():
                        if not isinstance(kind, str) or type(value) is not int or not 0 <= value <= 99999:
                            raise RfcError("Contador anterior inválido.")
                        key = f"rfc_{kind.lower()}"
                        manifest["counters"][key] = max(manifest["counters"].get(key, 0), value)
                    # Persistir primero el máximo: una interrupción no libera identidades.
                    controller.save(manifest_path, manifest)
                    del state["counters"]
                    atomic_write(state_path, json.dumps(state, ensure_ascii=False, indent=2) + "\n")
                (path / "rfcs").mkdir(exist_ok=True)
                yield path, state, state_path, manifest, manifest_path
        except ValueError as error:
            if isinstance(error, RfcError):
                raise
            raise RfcError(str(error)) from error

    def _fill(self, text, fields, sections):
        allowed = metadata(self._template())
        for key, value in fields.items():
            if key not in allowed or key in {"status", "type", "supersedes", "superseded_by"}:
                raise RfcError(f"Campo no editable con este comando: {key}")
            if not isinstance(value, str) or any(c in value for c in "\r\n\x00"):
                raise RfcError(f"El campo {key} debe ser texto de una línea.")
            pattern = rf"^(- \*\*{re.escape(key)}:\*\*).*$"
            text, count = re.subn(pattern, lambda m: f"{m[1]} {value}".rstrip(), text, flags=re.M)
            if count != 1:
                raise RfcError(f"Campo ausente o duplicado: {key}")
        headings = re.findall(r"^## (.+)$", self._template(), re.M)
        for heading, value in sections.items():
            if heading not in headings or heading == "Metadata":
                raise RfcError(f"Sección no editable: {heading}")
            if not isinstance(value, str) or re.search(r"^#{1,2} ", value, re.M) or "\x00" in value:
                raise RfcError(f"Contenido inválido para la sección {heading}.")
            pattern = rf"(^## {re.escape(heading)}\n).*?(?=^## |\Z)"
            text, count = re.subn(pattern, lambda m: m[1] + "\n" + value.strip() + "\n\n", text, flags=re.M | re.S)
            if count != 1:
                raise RfcError(f"Sección ausente o duplicada: {heading}")
        return text.rstrip() + "\n"

    @staticmethod
    def _remember(state, identity, text):
        state["observed"][identity] = {
            "status": metadata(text).get("status"),
            "sha256": hashlib.sha256(text.encode()).hexdigest(),
        }

    def create(self, project, rfc_type, title, *, fields=None, sections=None):
        """Crea un borrador. Reserva el correlativo antes de publicar el archivo."""
        vocabulary = (self.root / "specs/ARTIFACTS.md").read_text(encoding="utf-8")
        block = vocabulary.split("## Tipos de RFC\n", 1)[-1].split("\n## ", 1)[0]
        types = re.findall(r"^- ([A-Z]+):", block, re.M)
        if rfc_type not in types:
            raise RfcError("Tipo no admitido por ARTIFACTS.md.")
        if not isinstance(title, str) or not title.strip() or any(
            ord(c) < 32 or c in '/\\<>' for c in title
        ) or len(title.encode("utf-8")) > 180:
            raise RfcError("Título vacío, demasiado largo o incompatible con un nombre de archivo.")
        text = self._template()
        text = re.sub(r"^### [A-Z]+-<identificador>\n", "", text, flags=re.M)
        text = text.replace("- **type:**", f"- **type:** {rfc_type}")
        text = self._fill(text, {"date": date.today().isoformat(), **(fields or {})}, sections or {})
        with self._storage(project) as (path, state, state_path, manifest, manifest_path):
            counter_key = f"rfc_{rfc_type.lower()}"
            previous = manifest["counters"].get(counter_key, 0)
            if type(previous) is not int or not 0 <= previous <= 99999:
                raise RfcError("Contador inválido.")
            for existing in (path / "rfcs").iterdir():
                match = re.match(rf"RFC-{rfc_type}(\d{{5}}) — ", existing.name)
                if match:
                    previous = max(previous, int(match[1]))
            if previous == 99999:
                raise RfcError("Correlativo agotado.")
            identity = f"RFC-{rfc_type}{previous + 1:05d}"
            manifest["counters"][counter_key] = previous + 1
            ProjectController.save(manifest_path, manifest)
            text = text.replace("# RFC-<TIPO><nnnnn> — <Título>", f"# {identity} — {title.strip()}", 1)
            destination = path / "rfcs" / f"{identity} — {title.strip()}.md"
            with destination.open("x", encoding="utf-8") as stream:
                stream.write(text)
            self._remember(state, identity, text)
            atomic_write(state_path, json.dumps(state, ensure_ascii=False, indent=2) + "\n")
        return RfcResult(identity, destination, text)

    def update(self, project, identity, *, fields=None, sections=None):
        """Completa campos o secciones, sin transiciones ni cambios de identidad."""
        if not re.fullmatch(r"RFC-[A-Z]+[0-9]{5}", identity):
            raise RfcError("Identificador RFC inválido.")
        with self._storage(project) as (path, state, state_path, manifest, manifest_path):
            candidates = list((path / "rfcs").glob(f"{identity} — *.md"))
            if len(candidates) != 1 or candidates[0].is_symlink():
                raise RfcError("Debe existir exactamente un documento RFC regular.")
            destination = candidates[0]
            text = destination.read_text(encoding="utf-8")
            if not text.startswith(f"# {destination.stem}\n"):
                raise RfcError("La identidad del encabezado no coincide con el archivo.")
            observed = state["observed"].get(identity, {})
            current = metadata(text).get("status")
            if current != "proposed" or observed.get("status") in {"approved", "superseded"}:
                self._remember(state, identity, text) if current in {"approved", "superseded"} else None
                atomic_write(state_path, json.dumps(state, ensure_ascii=False, indent=2) + "\n")
                raise RfcError("Solo puede editarse una RFC en proposed; la RFC está bloqueada.")
            updated = self._fill(text, fields or {}, sections or {})
            atomic_write(destination, updated)
            self._remember(state, identity, updated)
            atomic_write(state_path, json.dumps(state, ensure_ascii=False, indent=2) + "\n")
        return RfcResult(identity, destination, updated)
