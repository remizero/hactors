#!/usr/bin/env bash
set -e

cd "$( dirname "${BASH_SOURCE[0]}" )"

for env in success/.env apps/hactors/.env; do
  if [ -f "$env" ]; then
    echo "· $env ya existe, se conserva"
  else
    cp "${env%.env}env.example" "$env"
    echo "· creado $env"
  fi
done

if [ ! -d .venv ]; then
  python3 -m venv .venv
  echo "· creado .venv"
fi

./.venv/bin/pip install --quiet -r requirements.txt
./.venv/bin/pip install --quiet -e ../cli
echo "· dependencias instaladas"

cat <<'EOF'

Arrancar el viewer:

  cd tools/viewer && ./.venv/bin/python wsgi.py

Consulta el host y puerto configurados en success/.env.
Guía de uso: ../../docs/VIEWER.md

EOF
