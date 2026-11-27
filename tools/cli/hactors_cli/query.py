"""Modelo de lectura de proyectos y RFC, sin escrituras ni dependencias web."""

from pathlib import Path
import re

from .controller import metadata
from .project import ProjectController
from .storage import project_path


class QueryController:
    def __init__(self, root):
        self.root = Path(root).resolve()

    def _row(self, directory):
        row = {"name": directory.name, "description": "", "created_at": "",
               "counters": {}, "rfcs": [], "problems": []}
        try:
            project_path(self.root, directory.name)
            if not directory.is_dir():
                raise ValueError("El proyecto no es un directorio.")
            manifest = ProjectController.load(directory / "project.yaml", directory.name)
            row.update({key: manifest[key] for key in ("description", "created_at", "counters")})
            rfcs = directory / "rfcs"
            if not rfcs.is_dir():
                raise ValueError("Falta el directorio rfcs/.")
            for file in sorted(rfcs.glob("*.md")):
                try:
                    if file.is_symlink() or not file.is_file():
                        raise ValueError("La RFC debe ser un archivo regular sin enlaces simbólicos.")
                    match = re.fullmatch(r"(RFC-[A-Z]+[0-9]{5}) — (.+)\.md", file.name)
                    if not match:
                        raise ValueError("Nombre de RFC no reconocido.")
                    text = file.read_text(encoding="utf-8")
                    if not text.startswith(f"# {file.stem}\n"):
                        raise ValueError("El encabezado no coincide con el nombre de la RFC.")
                    fields = metadata(text)
                    if fields.get("status") not in {"proposed", "approved", "superseded"}:
                        raise ValueError("Estado RFC no reconocido.")
                    row["rfcs"].append({"id": match[1], "title": match[2],
                                        "status": fields["status"], "metadata": fields,
                                        "path": str(file.relative_to(self.root))})
                except (OSError, ValueError) as error:
                    row["problems"].append(f"{file.name}: {error}")
            identities = [rfc["id"] for rfc in row["rfcs"]]
            for identity in sorted(set(identities)):
                if identities.count(identity) > 1:
                    row["problems"].append(f"Identidad duplicada: {identity}")
        except (OSError, ValueError) as error:
            row["problems"].append(str(error))
        return row

    def load(self, project="", rfc=""):
        base = self.root / "projects"
        if not base.is_dir() or base.is_symlink():
            raise ValueError("La raíz debe contener projects/ sin enlaces simbólicos.")
        projects = [self._row(path) for path in sorted(base.iterdir())
                    if not path.name.startswith(".") and (path.is_dir() or path.is_symlink())]
        selected = next((row for row in projects if row["name"] == project), None)
        problems = []
        if project and selected is None:
            problems.append("El proyecto solicitado no existe.")
        document = None
        if rfc:
            candidates = [item for item in selected["rfcs"] if item["id"] == rfc] if selected else []
            if len(candidates) != 1:
                problems.append("La RFC solicitada no existe o no tiene una identidad única.")
            else:
                item = candidates[0]
                path = self.root / item["path"]
                if path.is_symlink() or path.resolve().parent != (base / project / "rfcs").resolve():
                    raise ValueError("La RFC está fuera del almacenamiento permitido.")
                document = {**item, "content": path.read_text(encoding="utf-8")}
        return {"root": str(self.root), "projects": projects, "selected": selected,
                "document": document, "problems": problems,
                "counts": {"projects": len(projects),
                           "rfcs": sum(len(row["rfcs"]) for row in projects),
                           "problems": len(problems) + sum(len(row["problems"]) for row in projects)}}
