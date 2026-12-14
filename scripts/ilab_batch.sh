#!/bin/bash -l
#SBATCH --job-name=dao
#SBATCH --gpus=1
#SBATCH --mem=32g
#SBATCH --output=slurm_%x_%j.log
#
# Run part of an experiment grid on one GPU. Run scripts/ilab_setup.sh once first, then submit from the
# repository folder. Arguments go to experiments.run_batch:
#
#     sbatch scripts/ilab_batch.sh --grid original --reps 30 --temperature 0.7 --seed-base 1 \
#         --outdir results/ilab_original --shard 1/4
#
# Finished games are skipped, so if a job is stopped, submit the same command again.
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"

BASE="${DAO_BASE:-/common/users/$USER/dao_bribery}"
export OLLAMA_MODELS="$BASE/models"
# GPU machines are shared, so use a port of our own instead of the default 11434.
export OLLAMA_HOST="127.0.0.1:$((20000 + ${SLURM_JOB_ID:-$RANDOM} % 20000))"
export OLLAMA_URL="http://$OLLAMA_HOST"
export PYTHONUNBUFFERED=1

echo "Host $(hostname), commit $(git rev-parse --short HEAD 2>/dev/null || echo unknown), arguments: $*"
nvidia-smi --query-gpu=name,memory.total --format=csv || echo "WARNING: no GPU visible"

server_log="ollama_${SLURM_JOB_ID:-local}.log"
"$BASE/ollama/bin/ollama" serve > "$server_log" 2>&1 &
server=$!
trap 'kill $server 2>/dev/null || true' EXIT

ready=0
for _ in $(seq 120); do
    if curl -fs "$OLLAMA_URL/api/version"; then ready=1; echo; break; fi
    kill -0 $server 2>/dev/null || break
    sleep 1
done
if [ $ready -ne 1 ]; then
    echo "ERROR: Ollama did not start. Last lines of $server_log:"
    tail -20 "$server_log"
    exit 1
fi

"$BASE/venv/bin/python" -m experiments.run_batch "$@"
# The PROCESSOR column should say GPU. If it says CPU, games will be as slow as on a laptop.
"$BASE/ollama/bin/ollama" ps
