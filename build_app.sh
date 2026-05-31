#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -d .venv ]; then
  uv venv --python=3.12 .venv
fi
source .venv/bin/activate
uv pip install -e '.[test,desktop]'

rm -rf build dist
pyinstaller markitdown_web.spec --noconfirm

echo "Built: $(pwd)/dist/MarkItDown.app"
