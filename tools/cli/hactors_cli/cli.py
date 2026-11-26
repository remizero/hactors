"""Adaptador de terminal: argumentos, despacho y presentación."""

import argparse
import json
from pathlib import Path
import sys

from .commands import project, rfc


def discover_root():
    for path in (Path.cwd(), *Path.cwd().parents):
        if (path / "specs/templates/RFC_TEMPLATE.md").is_file():
            return path
    return Path.cwd()


def main(argv=None):
    parser = argparse.ArgumentParser(prog="hactors")
    parser.add_argument("--root", type=Path, default=None, help="Raíz de HACTORS; por defecto se busca desde el directorio actual.")
    parser.add_argument("--json", action="store_true", help="Salida estructurada.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    rfc.register(subparsers)
    project.register(subparsers)
    args = parser.parse_args(argv)
    try:
        result = args.handler(args, args.root or discover_root())
    except (ValueError, OSError) as error:
        if args.json:
            print(json.dumps({"error": str(error)}, ensure_ascii=False), file=sys.stderr)
        else:
            print(f"Error: {error}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps({"identity": result.identity, "path": str(result.path), "content": result.content}, ensure_ascii=False))
    else:
        print(result.path)
    return 0
