#!/usr/bin/env bash
# Run one batch of experiments in the GPU workspace: one job at a time, results
# pushed after each job so a later failure loses nothing, stopping at the first
# failure. Whatever happens, the GPU is released on exit.
#
#     bash scripts/run_queue.sh floor-tile
#
# Logs go to logs/<job>.log.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p logs

say() { echo "[$(date +%H:%M:%S)] $*"; }

release_gpu() {
    # A clean exit leaves nothing behind; an interrupted one can orphan vLLM's engine,
    # which renames itself VLLM::EngineCore - so match that, not the Python path.
    pkill -f "vllm serve" 2>/dev/null || true
    sleep 3
    pkill -9 -f "VLLM" 2>/dev/null || true
    sleep 2
}
trap release_gpu EXIT

push() {
    git add -A experiments/runs
    git diff --cached --quiet || git commit -q -m "$1"
    git pull --rebase -q && git push -q
    say "pushed: $1"
}

gpu() {  # gpu <job> <model folder> <levels...>
    local job=$1 model=$2
    shift 2
    say "$job: $model, levels $*"
    .venv/bin/python scripts/run_experiment.py --model "$model" --subset "$SUBSET" --levels "$@" \
        2>&1 | tee "logs/$job.log"
    release_gpu
    push "$job"
}

serve() {  # serve <model folder> <name>: a local OpenAI-compatible server, waited for
    VLLM_USE_FLASHINFER_SAMPLER=0 HF_HUB_OFFLINE=1 nohup .venv/bin/vllm serve "$1" --served-model-name "$2" \
        --reasoning-parser qwen3 --max-model-len 16384 --gpu-memory-utilization 0.85 --port 8000 \
        > "logs/serve-$2.log" 2>&1 &
    local pid=$!
    until curl -s --noproxy '*' http://127.0.0.1:8000/v1/models >/dev/null; do
        if ! kill -0 "$pid" 2>/dev/null; then
            say "the server died; its log ends with:"
            tail -20 "logs/serve-$2.log"
            exit 1
        fi
        sleep 5
    done
    say "server up: $2"
}

served() {  # served <job> <name> <levels...>: run_gateway.py against the local server
    local job=$1 name=$2
    shift 2
    say "$job: $name on the local server, levels $*"
    no_proxy=127.0.0.1,localhost LOCAL_URL=http://127.0.0.1:8000/v1 LOCAL_KEY=none \
        python3 scripts/run_gateway.py --base-url-var LOCAL_URL --key-var LOCAL_KEY --model "$name" \
        --subset "$SUBSET" --levels "$@" 2>&1 | tee "logs/$job.log"
    release_gpu
    push "$job"
}

case "${1:-}" in
    floor-tile)
        SUBSET=floor-tile
        git pull --rebase -q
        release_gpu
        gpu "3B-floor-tile" models/Qwen2.5-3B-Instruct L0 L1 L2 L3 L3n L4
        gpu "7B-floor-tile" models/Qwen2.5-7B-Instruct L0 L1 L2 L3 L3n L4
        serve models/Qwen3-4B Qwen3-4B
        served "Qwen3-4B-floor-tile" Qwen3-4B L0 L2 L3 L4p L4
        say "batch done"
        ;;
    *)
        echo "usage: bash scripts/run_queue.sh floor-tile" >&2
        exit 2
        ;;
esac
