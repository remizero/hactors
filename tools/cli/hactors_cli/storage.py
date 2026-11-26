"""Primitivas compartidas de persistencia."""

import os
from pathlib import Path
import re
import tempfile


def project_path(root, name):
    if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", name):
        raise ValueError("Nombre de proyecto inválido.")
    base = Path(root).resolve() / "projects"
    if not base.is_dir() or base.is_symlink():
        raise ValueError("La raíz debe contener projects/ sin enlaces simbólicos.")
    path = base / name
    for candidate in (path, path / "rfcs", path / ".hactors", path / "project.yaml"):
        if candidate.is_symlink():
            raise ValueError("No se admiten enlaces simbólicos en el almacenamiento.")
    return path


def atomic_write(path, content):
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=".hactors-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
