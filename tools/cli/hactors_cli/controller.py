"""API de aplicación reutilizable sin dependencias de terminal ni HTTP."""

from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
import re

from .project import ProjectController
from .storage import atomic_write, project_path


RFC_STATUSES = frozenset({"proposed", "draft", "approved", "superseded"})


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

    def _types(self):
        vocabulary = (self.root / "specs/ARTIFACTS.md").read_text(encoding="utf-8")
        block = vocabulary.split("## Tipos de RFC\n", 1)[-1].split("\n## ", 1)[0]
        return re.findall(r"^- ([A-Z]+):", block, re.M)

    @staticmethod
    def _set_metadata(text, key, value):
        before, separator, rest = text.partition("## Metadata\n")
        block, boundary, after = rest.partition("\n## ")
        pattern = rf"^(- \*\*{re.escape(key)}:\*\*).*$"
        block, count = re.subn(pattern, lambda m: f"{m[1]} {value}".rstrip(), block, flags=re.M)
        if not separator or count != 1:
            raise RfcError(f"Campo ausente o duplicado en Metadata: {key}")
        return before + separator + block + boundary + after

    def _document(self, project, identity):
        if not isinstance(identity, str):
            raise RfcError("El identificador RFC debe ser texto.")
        match = re.fullmatch(r"RFC-([A-Z]+)([0-9]{5})", identity)
        if not match or match[1] not in self._types() or int(match[2]) == 0:
            raise RfcError("Identificador RFC inválido.")
        files = list((project / "rfcs").glob(f"{identity} — *.md"))
        if len(files) != 1 or files[0].is_symlink() or not files[0].is_file():
            raise RfcError("Debe existir exactamente un documento RFC regular.")
        path = files[0]
        text = path.read_text(encoding="utf-8")
        if not text.startswith(f"# {path.stem}\n"):
            raise RfcError("La identidad del encabezado no coincide con el archivo.")
        fields = metadata(text)
        template = self._template()
        if set(fields) != set(metadata(template)):
            raise RfcError("La metadata no corresponde a la plantilla RFC.")
        if fields["type"] != match[1] or fields["status"] not in RFC_STATUSES:
            raise RfcError("Tipo o estado RFC inválido.")
        try:
            date.fromisoformat(fields["date"])
        except ValueError as error:
            raise RfcError("La fecha RFC debe ser una fecha ISO 8601 válida.") from error
        # No confundir encabezados de ejemplos cercados con secciones reales.
        visible, fence = [], None
        for line in text.splitlines():
            marker = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
            if marker and fence is None:
                fence = marker[1]
            elif marker and fence and marker[1][0] == fence[0] and len(marker[1]) >= len(fence):
                fence = None
            elif fence is None:
                visible.append(line)
        if fence or re.findall(r"^## (.+)$", "\n".join(visible), re.M) != re.findall(r"^## (.+)$", template, re.M):
            raise RfcError("Las secciones de la RFC no corresponden a la plantilla.")
        if sum(line.startswith("# ") for line in visible) != 1:
            raise RfcError("La RFC debe tener un único encabezado principal.")
        return path, text, fields

    @staticmethod
    def _actor(actor):
        if actor not in {"human", "agent"}:
            raise RfcError("Actor inválido: debe ser human o agent.")

    @staticmethod
    def _event(state, identity, actor, previous, target, successor=None):
        state["observed"][identity].setdefault("history", []).append({
            "actor": actor, "from": previous, "to": target,
            "at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
            **({"superseded_by": successor} if successor else {}),
        })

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
                for record in state["observed"].values():
                    if (not isinstance(record, dict)
                        or record.get("status") not in RFC_STATUSES
                        or not isinstance(record.get("history", []), list)
                        or not all(isinstance(event, dict) for event in record.get("history", []))):
                        raise RfcError("Registro de estados observados inválido.")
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
        state["observed"].setdefault(identity, {}).update({
            "status": metadata(text).get("status"),
            "sha256": hashlib.sha256(text.encode()).hexdigest(),
        })

    def create(self, project, rfc_type, title, *, fields=None, sections=None,
               actor="agent", status="proposed", supersedes=None):
        """Crea un borrador. Reserva el correlativo antes de publicar el archivo."""
        self._actor(actor)
        if status not in {"proposed", "draft", "approved"} or (actor == "agent" and status != "proposed"):
            raise RfcError("El agente solo crea proposed; el humano puede crear proposed, draft o approved.")
        if rfc_type not in self._types():
            raise RfcError("Tipo no admitido por ARTIFACTS.md.")
        if not isinstance(title, str) or not title.strip() or any(
            ord(c) < 32 or c in '/\\<>' for c in title
        ) or len(title.encode("utf-8")) > 180:
            raise RfcError("Título vacío, demasiado largo o incompatible con un nombre de archivo.")
        text = self._template()
        text = re.sub(r"^### [A-Z]+-<identificador>\n", "", text, flags=re.M)
        text = text.replace("- **type:**", f"- **type:** {rfc_type}")
        text = self._fill(text, {"date": date.today().isoformat(), **(fields or {})}, sections or {})
        text = self._set_metadata(text, "status", status)
        try:
            date.fromisoformat(metadata(text)["date"])
        except ValueError as error:
            raise RfcError("La fecha RFC debe ser una fecha ISO 8601 válida.") from error
        with self._storage(project) as (path, state, state_path, manifest, manifest_path):
            if supersedes is not None:
                _, _, predecessor = self._document(path, supersedes)
                if (predecessor["status"] != "proposed"
                    or state["observed"].get(supersedes, {}).get("status", "proposed") != "proposed"
                    or predecessor["superseded_by"].strip().lower() not in {"", "null", "none", "~"}):
                    raise RfcError("La RFC antecedente debe estar proposed y sin sucesora asignada.")
                text = self._set_metadata(text, "supersedes", supersedes)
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
            self._event(state, identity, actor, None, status)
            atomic_write(state_path, json.dumps(state, ensure_ascii=False, indent=2) + "\n")
        return RfcResult(identity, destination, text)

    def transition(self, project, identity, target, *, actor="agent", superseded_by=None):
        """Transición humana explícita; nunca aprueba por editar metadata genérica."""
        self._actor(actor)
        if actor != "human":
            raise RfcError("Las transiciones de RFC requieren actor human.")
        if target not in {"draft", "approved", "superseded"}:
            raise RfcError("Destino no permitido.")
        if target != "superseded" and superseded_by is not None:
            raise RfcError("superseded_by solo se admite al pasar a superseded.")
        if superseded_by is not None and not isinstance(superseded_by, str):
            raise RfcError("superseded_by debe ser una identidad RFC textual.")
        directory = project_path(self.root, project)
        if not (directory / "project.yaml").is_file():
            raise RfcError("El proyecto debe existir antes de transicionar una RFC.")
        with self._storage(project) as (path, state, state_path, _, _manifest_path):
            destination, text, fields = self._document(path, identity)
            observed = state["observed"].get(identity, {})
            if fields["status"] != "proposed" or observed.get("status", "proposed") != "proposed":
                if fields["status"] != "proposed" and observed.get("status", "proposed") == "proposed":
                    self._remember(state, identity, text)
                    atomic_write(state_path, json.dumps(state, ensure_ascii=False, indent=2) + "\n")
                raise RfcError("Solo se permiten transiciones desde proposed.")
            successor = None
            if target == "superseded":
                declared = fields["superseded_by"].strip()
                if declared.lower() in {"", "null", "none", "~"}:
                    declared = ""
                successor = superseded_by if superseded_by is not None else declared
                if not successor or successor.lower() in {"null", "none", "~"}:
                    raise RfcError("superseded requiere una RFC sucesora en superseded_by.")
                if successor == identity or (declared and declared != successor):
                    raise RfcError("La sucesora no puede ser la propia RFC ni contradecir la asignada.")
                _, _, replacement = self._document(path, successor)
                if replacement["status"] == "superseded" or replacement["supersedes"] != identity:
                    raise RfcError("La sucesora debe estar vigente y declarar supersedes hacia esta RFC.")
                if state["observed"].get(successor, {}).get("status") == "superseded":
                    raise RfcError("La sucesora figura sustituida en el registro persistido.")
                text = self._set_metadata(text, "superseded_by", successor)
            elif fields["superseded_by"].strip().lower() not in {"", "null", "none", "~"}:
                raise RfcError("Una RFC con sucesora asignada debe resolver su sustitución antes de otra transición.")
            text = self._set_metadata(text, "status", target)
            atomic_write(destination, text)
            self._remember(state, identity, text)
            self._event(state, identity, actor, "proposed", target, successor)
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
            if current != "proposed" or observed.get("status", "proposed") != "proposed":
                if current in RFC_STATUSES and current != "proposed":
                    self._remember(state, identity, text)
                atomic_write(state_path, json.dumps(state, ensure_ascii=False, indent=2) + "\n")
                raise RfcError("Solo puede editarse una RFC en proposed; la RFC está bloqueada.")
            updated = self._fill(text, fields or {}, sections or {})
            atomic_write(destination, updated)
            self._remember(state, identity, updated)
            atomic_write(state_path, json.dumps(state, ensure_ascii=False, indent=2) + "\n")
        return RfcResult(identity, destination, updated)
