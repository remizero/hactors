from pathlib import Path
import os

import mistune

from success.engine.infrastructure.SuccessController import SuccessController
from hactors_cli import QueryController, RfcController


MARKDOWN = mistune.create_markdown(escape=True, plugins=["table"])


class Projects(SuccessController):
    def _root(self):
        viewer_root = next(parent for parent in Path(__file__).resolve().parents
                           if (parent / "wsgi.py").is_file() and (parent / "success").is_dir())
        root = Path(os.environ.get("HACTORS_ROOT") or viewer_root.parents[1]).resolve()
        # La configuración no puede conectar por accidente con el repositorio de v1.
        if root != viewer_root.parents[1]:
            raise ValueError("HACTORS_ROOT debe apuntar a la raíz de este viewer.")
        return root

    def load(self, payload):
        root = self._root()
        result = QueryController(root).load(
            project=str(payload.get("proyecto", "")),
            rfc=str(payload.get("documento", "")),
            collection=str(payload.get("lista", "")),
        )
        if result["document"]:
            result["document"]["html"] = MARKDOWN(result["document"]["content"])
            try:
                result["operations"] = RfcController(root).transition_options(
                    result["selected"]["name"], result["document"]["id"])
            except (OSError, ValueError) as error:
                result["operations"] = {"targets": [], "reason": str(error), "revision": ""}
            result["operations"]["selecting_successor"] = payload.get("operacion") == "superseded"
        return result
