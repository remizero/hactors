import json
from pathlib import Path

from ..controller import RfcController, RfcError


def pairs(values):
    result = {}
    for value in values:
        key, separator, content = value.partition("=")
        if not separator or not key or key in result:
            raise RfcError("Use CLAVE=VALOR sin claves duplicadas.")
        result[key] = content
    return result


def payload(args):
    data = json.loads(args.data.read_text(encoding="utf-8")) if args.data else {}
    if not isinstance(data, dict) or set(data) - {"metadata", "sections"}:
        raise RfcError("El archivo de datos solo admite metadata y sections.")
    for name in ("metadata", "sections"):
        if not isinstance(data.get(name, {}), dict):
            raise RfcError(f"{name} debe ser un objeto JSON.")
    fields = {**data.get("metadata", {}), **pairs(args.field)}
    sections = {**data.get("sections", {}), **pairs(args.section)}
    for heading, filename in pairs(args.section_file).items():
        if heading in sections:
            raise RfcError(f"Sección duplicada: {heading}")
        sections[heading] = Path(filename).read_text(encoding="utf-8")
    return fields, sections


def create(args, root):
    fields, sections = payload(args)
    return RfcController(root).create(args.project, args.type, args.title, fields=fields, sections=sections,
                                      actor=args.actor, status=args.status, supersedes=args.supersedes)


def update(args, root):
    fields, sections = payload(args)
    if not fields and not sections:
        raise RfcError("Indique al menos un campo o sección para actualizar.")
    return RfcController(root).update(args.project, args.rfc, fields=fields, sections=sections)


def transition(args, root):
    return RfcController(root).transition(args.project, args.rfc, args.to,
                                        actor=args.actor, superseded_by=args.superseded_by)


def register(subparsers):
    for name, handler, description in (
        ("create-rfc", create, "Crear una RFC en proposed desde la plantilla vigente."),
        ("update-rfc", update, "Completar o sustituir campos y secciones de una RFC proposed."),
    ):
        parser = subparsers.add_parser(name, help=description, description=description)
        parser.add_argument("--project", required=True, help="Proyecto bajo projects/; se crea si no existe.")
        parser.add_argument("--data", type=Path, help="JSON con objetos metadata y sections.")
        parser.add_argument("--field", action="append", default=[], metavar="CLAVE=VALOR")
        parser.add_argument("--section", action="append", default=[], metavar="ENCABEZADO=TEXTO")
        parser.add_argument("--section-file", action="append", default=[], metavar="ENCABEZADO=ARCHIVO")
        if name == "create-rfc":
            parser.add_argument("--type", required=True)
            parser.add_argument("--title", required=True)
            parser.add_argument("--actor", choices=("agent", "human"), default="agent")
            parser.add_argument("--status", choices=("proposed", "draft", "approved"), default="proposed")
            parser.add_argument("--supersedes", help="Identidad de la RFC proposed o draft que esta propuesta sustituirá.")
        else:
            parser.add_argument("--rfc", required=True, help="Identificador, sin título ni extensión.")
        parser.set_defaults(handler=handler)
    parser = subparsers.add_parser("transition-rfc", help="Registrar una transición humana de estado RFC.")
    parser.add_argument("--project", required=True)
    parser.add_argument("--rfc", required=True, help="Identidad RFC, sin título ni extensión.")
    parser.add_argument("--to", choices=("draft", "approved", "superseded"), required=True)
    parser.add_argument("--actor", choices=("human", "agent"), required=True,
                        help="Declaración de actor; las transiciones requieren human.")
    parser.add_argument("--superseded-by", help="Identidad de la sucesora; se asigna antes de fijar superseded.")
    parser.set_defaults(handler=transition)
