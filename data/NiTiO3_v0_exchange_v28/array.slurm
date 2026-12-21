#!/bin/bash
#SBATCH --job-name=nti-v0ex28
#SBATCH --account=nparan
#SBATCH --partition=hamsi
#SBATCH --nodes=1
#SBATCH --ntasks=56
#SBATCH --cpus-per-task=1
#SBATCH --time=02:00:00
#SBATCH --array=0-3%4
#SBATCH --no-requeue
#SBATCH --output=logs/slurm_%A_%a.out
#SBATCH --error=logs/slurm_%A_%a.err
set -euo pipefail
cd /arf/scratch/nparan/NiTiO3/NiTiO3_v0_exchange_v28
sha256sum -c inputs.sha256
sha256sum -c pseudo.sha256
IFS=$'\t' read -r task cfg u < <(sed -n "$((SLURM_ARRAY_TASK_ID+2))p" cases.tsv)
source environment.sh
cd "$task"
test ! -e scf.out
mkdir -p work
rc=0
mpirun pw.x -npool 2 -in scf.in > scf.out 2> scf.err || rc=$?
printf '%s\n' "$rc" > qe_exit_code.txt
test "$rc" -eq 0
python3 ../check_final.py "$task" > verification.log 2>&1
if ! python3 ../cleanup_finished_wfc.py "$task" > cleanup.log 2>&1; then
    printf '%s\n' 'Wavefunction cleanup did not complete. See cleanup.log.' >&2
fi
