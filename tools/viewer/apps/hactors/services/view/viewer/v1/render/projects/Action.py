from success.engine.io.SuccessViewAction import SuccessViewAction
from success.engine.io.SuccessOutput import SuccessOutput
import re
import secrets

from flask import flash, redirect, render_template, request, session, url_for
from hactors_cli import RfcController

from apps.hactors.services.view.viewer.v1.render.projects.Input import Input
from apps.hactors.services.view.viewer.v1.render.projects.Response import Response
from apps.hactors.modules.hactors.v1.view.controllers.Projects import Projects


class Action(SuccessViewAction):
    def __init__(self):
        super().__init__(Input(), SuccessOutput(), Response(), Projects())
        self._controllerMethod = "load"
        self._outputSpec.template = "projects.html"

    def get(self):
        session.setdefault("rfc_csrf", secrets.token_urlsafe(32))
        return self.execute(self._controllerMethod)

    def dispatch_request(self):
        if request.method == "POST":
            return self.post()
        return super().dispatch_request()

    def post(self):
        payload = {"proyecto": request.args.get("proyecto", ""),
                   "documento": request.args.get("documento", ""), "operacion": ""}
        try:
            if request.content_length and request.content_length > 1024 * 1024:
                raise ValueError("El archivo supera el límite de 1 MiB.")
            token = request.form.get("csrf", "")
            if not token or not secrets.compare_digest(token.encode(), session.get("rfc_csrf", "").encode()):
                raise ValueError("La operación no pertenece a esta sesión. Recarga la página.")
            revision = request.form.get("revision", "")
            if not revision:
                raise ValueError("Falta la revisión del documento. Recarga la página.")
            target = request.form.get("target", "")
            successor, content = None, None
            if target == "superseded":
                payload["operacion"] = "superseded"
                upload = request.files.get("successor_file")
                if not upload or not upload.filename or not upload.filename.lower().endswith(".md"):
                    raise ValueError("Selecciona el archivo Markdown de la RFC sucesora.")
                raw = upload.read(1024 * 1024 + 1)
                if len(raw) > 1024 * 1024:
                    raise ValueError("El archivo supera el límite de 1 MiB.")
                content = raw.decode("utf-8-sig").replace("\r\n", "\n")
                match = re.match(r"^# (RFC-[A-Z]+[0-9]{5}) — ", content)
                if not match:
                    raise ValueError("El archivo no tiene un encabezado RFC válido.")
                successor = match[1]
            RfcController(self._controller._root()).transition(
                payload["proyecto"], payload["documento"], target, actor="human",
                superseded_by=successor, expected_revision=revision, successor_content=content)
        except (OSError, ValueError) as error:
            model = self._controller.load(payload)
            model["operation_error"] = str(error)
            return render_template("projects.html", data=model), 400
        flash(f"Estado actualizado a {target}.")
        return redirect(url_for(request.endpoint, proyecto=payload["proyecto"],
                                documento=payload["documento"]), code=303)
