#!/bin/bash
#SBATCH --job-name=nti-pbe32
#SBATCH --account=nparan
#SBATCH --partition=hamsi
#SBATCH --nodes=1
#SBATCH --ntasks=56
#SBATCH --cpus-per-task=1
#SBATCH --time=02:00:00
#SBATCH --array=0-1%2
#SBATCH --no-requeue
#SBATCH --output=logs/slurm_%A_%a.out
#SBATCH --error=logs/slurm_%A_%a.err
set -euo pipefail
cd /arf/scratch/nparan/NiTiO3/NiTiO3_ncpbe_v32
sha256sum -c inputs.sha256
n=$(sed -n "$((SLURM_ARRAY_TASK_ID+1))p" cases.tsv)
source /arf/scratch/nparan/NiTiO3/NiTiO3_v0_exchange_v28/environment.sh
cd "$n"; test ! -e scf.out; mkdir -p work
rc=0
mpirun pw.x -npool 2 -in scf.in > scf.out 2> scf.err || rc=$?
printf '%s\n' "$rc" > qe_exit_code.txt
test "$rc" -eq 0
grep -q "convergence has been achieved" scf.out
python3 ../cleanup_finished_wfc.py "$n" > cleanup.log 2>&1 || echo "cleanup failed" >&2
