#!/usr/bin/env bash
# Runs every experiment in the write-up. Takes ~1 hour; costs roughly £9 in API usage.
# Run from backend/ with the virtualenv active.
set -euo pipefail
LOG=logs
inspect eval evals/tasks.py@pipeline     -T config=original --epochs 2 --log-dir $LOG --display none
inspect eval evals/tasks.py@pipeline     -T config=fixed    --epochs 3 --log-dir $LOG --display none
inspect eval evals/tasks.py@pipeline     -T config=grounded --epochs 2 --log-dir $LOG --display none
inspect eval evals/tasks.py@pipeline     -T config=rubric   --epochs 3 -T grade=false --log-dir $LOG --display none
inspect eval evals/tasks.py@perturbation -T config=fixed    --epochs 2 --log-dir $LOG --display none
inspect eval evals/tasks.py@perturbation -T config=rubric   --epochs 2 --log-dir $LOG --display none
echo "ALL RUNS DONE"
