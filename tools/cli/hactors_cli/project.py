"""Controlador de proyectos y fuente única de contadores."""

from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
import fcntl
from pathlib import Path
import re

import yaml

from .storage import atomic_write, project_path


class ProjectError(ValueError):
    """Proyecto inválido o ya existente."""


class UniqueLoader(yaml.SafeLoader):
    pass


def unique_mapping(loader, node):
    pairs = loader.construct_pairs(node, deep=True)
    result = {}
    for key, value in pairs:
        if not isinstance(key, str) or key in result:
            raise ProjectError("project.yaml contiene claves duplicadas o no textuales.")
        result[key] = value
    return result


UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping)


@dataclass(frozen=True)
class ProjectResult:
    identity: str
    path: Path
    content: str


class ProjectController:
    def __init__(self, root):
        self.root = Path(root).resolve()

    def _new(self, name, description):
        vocabulary = (self.root / "specs/ARTIFACTS.md").read_text(encoding="utf-8")
        block = vocabulary.split("## Tipos de RFC\n", 1)[-1].split("\n## ", 1)[0]
        types = re.findall(r"^- ([A-Z]+):", block, re.M)
        if not types:
            raise ProjectError("No se encuentran los tipos de RFC en ARTIFACTS.md.")
        counters = dict.fromkeys(("task", "action", "plan", "harness", "evidence", "finding", "adr"), 0)
        counters.update({f"rfc_{kind.lower()}": 0 for kind in types})
        return {"name": name, "description": description,
                "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
                "counters": counters}

    @staticmethod
    def save(path, data):
        atomic_write(path, yaml.safe_dump(data, allow_unicode=True, sort_keys=False))

    @staticmethod
    def load(path, name):
        try:
            data = yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueLoader)
        except yaml.YAMLError as error:
            raise ProjectError(f"project.yaml no es YAML válido: {error}") from error
        if not isinstance(data, dict) or data.get("name") != name:
            raise ProjectError("project.yaml no identifica al proyecto solicitado.")
        if not isinstance(data.get("description"), str) or not isinstance(data.get("created_at"), str):
            raise ProjectError("description y created_at deben ser texto.")
        try:
            timestamp = datetime.fromisoformat(data["created_at"].replace("Z", "+00:00"))
            if timestamp.utcoffset() is None or timestamp.utcoffset().total_seconds() != 0:
                raise ValueError("La fecha debe estar en UTC.")
        except ValueError as error:
            raise ProjectError("created_at debe ser una fecha ISO 8601 en UTC.") from error
        counters = data.get("counters")
        if not isinstance(counters, dict) or any(
            not isinstance(key, str) or type(value) is not int or not 0 <= value <= 99999
            for key, value in counters.items()
        ):
            raise ProjectError("Los contadores deben ser enteros entre 0 y 99999.")
        return data

    @contextmanager
    def locked(self, name):
        path = project_path(self.root, name)
        (path / ".hactors").mkdir(parents=True, exist_ok=True)
        lock = path / ".hactors/rfc.lock"
        if lock.is_symlink():
            raise ProjectError("El bloqueo no puede ser un enlace simbólico.")
        with lock.open("a", encoding="utf-8") as stream:
            fcntl.flock(stream, fcntl.LOCK_EX)
            try:
                yield path
            finally:
                fcntl.flock(stream, fcntl.LOCK_UN)

    def create(self, name, description=""):
        if not isinstance(description, str) or "\x00" in description:
            raise ProjectError("La descripción debe ser texto sin caracteres nulos.")
        path = project_path(self.root, name)
        if path.exists():
            raise ProjectError("El directorio del proyecto ya existe; no se sobrescribe.")
        data = self._new(name, description)
        with self.locked(name) as path:
            manifest = path / "project.yaml"
            if manifest.exists():
                raise ProjectError("El proyecto ya existe.")
            self._initialize(path, data)
        return ProjectResult(name, manifest, manifest.read_text(encoding="utf-8"))

    def _initialize(self, path, data):
        directories = [path / name for name in ("rfcs", "instances", "standards")]
        for directory in directories:
            if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
                raise ProjectError(f"No se puede crear el directorio: {directory.name}")
        for directory in directories:
            directory.mkdir(exist_ok=True)
        self.save(path / "project.yaml", data)

    def ensure_locked(self, path):
        """Usar únicamente dentro del bloqueo; conserva la creación implícita de RFC."""
        manifest = path / "project.yaml"
        if manifest.exists():
            return self.load(manifest, path.name)
        data = self._new(path.name, "")
        self._initialize(path, data)
        return data
