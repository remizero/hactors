from ..project import ProjectController


def create(args, root):
    return ProjectController(root).create(args.name, args.description)


def register(subparsers):
    parser = subparsers.add_parser("create-project", help="Crear un proyecto con project.yaml.")
    parser.add_argument("--name", required=True, help="Nombre del directorio y del proyecto.")
    parser.add_argument("--description", default="", help="Descripción del proyecto.")
    parser.set_defaults(handler=create)
