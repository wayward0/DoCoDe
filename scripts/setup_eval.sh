#!/usr/bin/env bash
# CPU-only evaluation environment: Planetarium (equivalence checker) + datasets.
# Kept apart from .venv so its pins can never disturb vLLM.   bash scripts/setup_eval.sh
#
# Planetarium and the pddl fork it needs come from vendor/, the copy every stored score was
# computed with. rustworkx 0.14 asks for NumPy 1, which current pyarrow (needed by datasets)
# refuses to load with; the two work together on NumPy 2, hence the override.
set -euo pipefail
cd "$(dirname "$0")/.."
PIP_INDEX="${PIP_INDEX:-https://pypi.tuna.tsinghua.edu.cn/simple}"
export UV_CACHE_DIR="$PWD/.cache/uv" PATH="$HOME/.local/bin:$PATH"
command -v uv >/dev/null || python3 -m pip install --user --quiet --index-url "$PIP_INDEX" uv
[ -x .venv-eval/bin/python ] || uv venv --python 3.12 .venv-eval || uv venv .venv-eval
override=$(mktemp)
trap 'rm -f "$override"' EXIT
echo "numpy>=2" > "$override"
uv pip install --python .venv-eval/bin/python --index-url "$PIP_INDEX" --override "$override" \
    -r vendor/requirements.txt datasets matplotlib jinja2 pyyaml aenum lark
uv pip install --python .venv-eval/bin/python --index-url "$PIP_INDEX" --editable .
echo "$PWD/vendor" > "$(.venv-eval/bin/python -c 'import sysconfig; print(sysconfig.get_path("purelib"))')/docode_vendor.pth"
.venv-eval/bin/python -c "import planetarium, datasets; print('planetarium OK; domains:', list(planetarium.DOMAINS))"
