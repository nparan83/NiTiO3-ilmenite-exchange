#!/bin/bash
#SBATCH --job-name=nti-v0ex27
#SBATCH --account=nparan
#SBATCH --partition=hamsi
#SBATCH --nodes=1
#SBATCH --ntasks=56
#SBATCH --cpus-per-task=1
#SBATCH --time=02:00:00
#SBATCH --array=0-1%2
#SBATCH --no-requeue
#SBATCH --output=slurm_%A_%a.out
#SBATCH --error=slurm_%A_%a.err
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
IFS=$'\t' read -r task cfg variant < <(sed -n "$((SLURM_ARRAY_TASK_ID+2))p" cases.tsv)
awk -v path="$task/scf.in" '$2 == path' inputs.sha256 | sha256sum -c -
cd "$task"
test ! -e scf.out
mkdir -p work
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 LMOD_PAGER=none
module purge
module load comp/oneapi/2023 lib/hdf5/1.14.3-oneapi-2023.0 apps/espresso/7.2-oneapi-2023.0
module list > modules.txt 2>&1
rc=0
mpirun pw.x -npool 2 -in scf.in > scf.out 2> scf.err || rc=$?
printf '%s\n' "$rc" > qe_exit_code.txt
test "$rc" -eq 0
grep -Fq 'convergence has been achieved' scf.out
grep -Fq 'JOB DONE.' scf.out
test -s "work/$task.save/data-file-schema.xml"
if ! python3 ../cleanup_finished_wfc.py "$task" > cleanup.log 2>&1; then
    printf '%s\n' 'Wavefunction cleanup did not complete. See cleanup.log.' >&2
fi
