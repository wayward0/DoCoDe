#!/usr/bin/env bash
# One-time setup of a GPU machine for DoCoDe. Safe to run again: finished steps are skipped.
#
#     bash scripts/setup_gpu.sh
#
# What it does:
#   1. creates .venv (Python 3.12 if uv can fetch it, otherwise the system Python)
#   2. installs vLLM (its wheels bring their own CUDA runtime; no nvcc needed) and ModelScope
#   3. downloads the two small models used by the smoke test (~9 GB)
# Everything lands inside the project folder (.venv/, .cache/, models/), all git-ignored.
#
# Override with environment variables:
#   PIP_INDEX   package index           (default: Tsinghua PyPI mirror)
#   MODELS      models to download      (default: "Qwen2.5-1.5B-Instruct Qwen2.5-3B-Instruct")

set -euo pipefail
cd "$(dirname "$0")/.."

PIP_INDEX="${PIP_INDEX:-https://pypi.tuna.tsinghua.edu.cn/simple}"
MODELS="${MODELS:-Qwen2.5-1.5B-Instruct Qwen2.5-3B-Instruct}"
export UV_CACHE_DIR="$PWD/.cache/uv"
export MODELSCOPE_CACHE="$PWD/.cache/modelscope"
export PATH="$HOME/.local/bin:$PATH"

step() { printf '\n\033[1m==> %s\033[0m\n' "$*"; }

step "0/4  GPU and disk"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader \
  || { echo "No NVIDIA GPU visible. Start a GPU workspace first."; exit 1; }
df -h "$PWD" | tail -1

step "1/4  uv (fast Python package installer)"
if ! command -v uv >/dev/null; then
  python3 -m pip install --user --quiet --index-url "$PIP_INDEX" uv \
    || curl -LsSf https://astral.sh/uv/install.sh | sh
fi
uv --version

step "2/4  virtual environment"
if [ ! -x .venv/bin/python ]; then
  uv venv --python 3.12 .venv \
    || { echo "Could not fetch Python 3.12; falling back to the system Python."; uv venv .venv; }
fi
.venv/bin/python --version

step "3/4  vLLM + ModelScope (several GB on the first run; be patient)"
uv pip install --python .venv/bin/python --index-url "$PIP_INDEX" vllm modelscope
uv pip install --python .venv/bin/python --index-url "$PIP_INDEX" --editable .

.venv/bin/python - <<'EOF'
import torch, vllm
print("torch", torch.__version__, "| cuda build", torch.version.cuda, "| cuda available", torch.cuda.is_available())
if torch.cuda.is_available():
    print("gpu", torch.cuda.get_device_name(0), "| capability", torch.cuda.get_device_capability(0))
print("vllm", vllm.__version__)
try:
    import xgrammar
    print("xgrammar", xgrammar.__version__)
except Exception as error:
    print("xgrammar NOT importable:", error)
EOF

step "4/4  models"
mkdir -p models
for model in $MODELS; do
  if [ -f "models/$model/config.json" ]; then
    echo "models/$model already present"
  else
    .venv/bin/modelscope download --model "Qwen/$model" --local_dir "models/$model"
  fi
done

step "done"
du -sh .venv models .cache 2>/dev/null || true
df -h "$PWD" | tail -1
cat <<'EOF'

Next:
    .venv/bin/python -m unittest discover -s tests -t .
    .venv/bin/python scripts/gpu_smoke_test.py --model models/Qwen2.5-1.5B-Instruct
EOF
