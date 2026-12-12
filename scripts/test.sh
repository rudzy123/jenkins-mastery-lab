#!/usr/bin/env bash
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

cd "${ROOT}"
if ! command -v python3 >/dev/null 2>&1; then
    echo "python3 is not on PATH. Tests were not executed."
    exit 1
fi
if ! python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)'; then
    echo "python3 is older than 3.11. TaskFlow requires 3.11 or newer. Tests were not executed."
    exit 1
fi
if [[ ! -d .venv ]]; then
    python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r app/requirements.txt -r requirements-dev.txt
pytest
