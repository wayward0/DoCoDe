#!/usr/bin/env bash
# CPU-only evaluation environment: Planetarium (equivalence checker) + datasets.
# Kept apart from .venv so its pins can never disturb vLLM.   bash scripts/setup_eval.sh
set -euo pipefail
cd "$(dirname "$0")/.."
PIP_INDEX="${PIP_INDEX:-https://pypi.tuna.tsinghua.edu.cn/simple}"
export UV_CACHE_DIR="$PWD/.cache/uv" PATH="$HOME/.local/bin:$PATH"
command -v uv >/dev/null || python3 -m pip install --user --quiet --index-url "$PIP_INDEX" uv
[ -x .venv-eval/bin/python ] || uv venv --python 3.12 .venv-eval || uv venv .venv-eval
uv pip install --python .venv-eval/bin/python --index-url "$PIP_INDEX" \
    "git+https://github.com/BatsResearch/planetarium.git" datasets
uv pip install --python .venv-eval/bin/python --index-url "$PIP_INDEX" --editable .
.venv-eval/bin/python -c "import planetarium, datasets; print('planetarium OK; domains:', list(planetarium.DOMAINS))"
