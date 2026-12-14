#!/bin/bash
# One-time setup on a Rutgers iLab machine (e.g. ilab1.cs.rutgers.edu). Run from the repository folder:
#
#     bash scripts/ilab_setup.sh
#
# Installs Python packages, Ollama and the model under /common/users/$USER (home is too small for models).
# No root needed. Safe to run again: finished steps are skipped.
set -euo pipefail

BASE="${DAO_BASE:-/common/users/$USER/dao_bribery}"
MODEL="${MODEL:-qwen3.5:9b}"
mkdir -p "$BASE"

if [ ! -x "$BASE/venv/bin/python" ]; then
    python3 -m venv "$BASE/venv"
fi
"$BASE/venv/bin/python" -m pip install --quiet --cache-dir "$BASE/pip_cache" -r requirements.txt zstandard

if [ ! -x "$BASE/ollama/bin/ollama" ]; then
    echo "Downloading Ollama..."
    rm -rf "$BASE/ollama.partial" && mkdir -p "$BASE/ollama.partial"
    # The archive is .tar.zst; unpack it with Python in case the machine has no zstd command.
    curl -fL https://ollama.com/download/ollama-linux-amd64.tar.zst \
        | "$BASE/venv/bin/python" -c 'import sys, zstandard; zstandard.ZstdDecompressor().copy_stream(sys.stdin.buffer, sys.stdout.buffer)' \
        | tar x -C "$BASE/ollama.partial"
    rm -rf "$BASE/ollama" && mv "$BASE/ollama.partial" "$BASE/ollama"
fi

# Pulling a model needs a running server, but not a GPU.
export OLLAMA_MODELS="$BASE/models" OLLAMA_HOST="127.0.0.1:$((20000 + RANDOM % 20000))"
"$BASE/ollama/bin/ollama" serve > "$BASE/setup_server.log" 2>&1 &
server=$!
trap 'kill $server 2>/dev/null || true' EXIT
for _ in $(seq 60); do
    curl -fs "http://$OLLAMA_HOST/api/version" > /dev/null && break
    sleep 1
done
"$BASE/ollama/bin/ollama" pull "$MODEL"
"$BASE/ollama/bin/ollama" list

"$BASE/venv/bin/python" -m pytest tests -q -p no:cacheprovider
echo "Setup finished. Next: sbatch scripts/ilab_batch.sh (see README)."
