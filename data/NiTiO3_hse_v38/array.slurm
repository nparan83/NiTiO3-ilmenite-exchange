#!/bin/bash
#SBATCH --job-name=nti-hse38
#SBATCH --account=nparan
#SBATCH --partition=hamsi
#SBATCH --nodes=2
#SBATCH --ntasks=112
#SBATCH --cpus-per-task=1
#SBATCH --time=09:00:00
#SBATCH --array=0-2%3
#SBATCH --no-requeue
#SBATCH --output=logs/slurm_%A_%a.out
#SBATCH --error=logs/slurm_%A_%a.err
set -euo pipefail
cd /arf/scratch/nparan/NiTiO3/NiTiO3_hse_v38
sha256sum -c inputs.sha256
n=$(sed -n "$((SLURM_ARRAY_TASK_ID+1))p" cases.tsv)
source /arf/scratch/nparan/NiTiO3/NiTiO3_v0_exchange_v28/environment.sh
export I_MPI_OFI_PROVIDER=psm3
export I_MPI_JOB_RESPECT_PROCESS_PLACEMENT=0
cd "$n"; test ! -e scf.out; mkdir -p work
rc=0
mpirun -np 96 -ppn 48 pw.x -npool 1 -in scf.in > scf.out 2> scf.err || rc=$?
printf '%s\n' "$rc" > qe_exit_code.txt
test "$rc" -eq 0
grep -q "convergence has been achieved" scf.out
python3 ../cleanup_finished_wfc.py "$n" > cleanup.log 2>&1 || echo "cleanup failed" >&2
