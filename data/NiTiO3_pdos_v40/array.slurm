#!/bin/bash
#SBATCH --account=nparan
#SBATCH --partition=hamsi
#SBATCH --cpus-per-task=1
#SBATCH --no-requeue
#SBATCH --output=logs/slurm_%A_%a.out
#SBATCH --error=logs/slurm_%A_%a.err
#SBATCH -J v40pdos
#SBATCH --nodes=1
#SBATCH --ntasks=56
#SBATCH --time=06:00:00
#SBATCH --array=0-2%3
set -euo pipefail
cd /arf/scratch/nparan/NiTiO3/NiTiO3_pdos_v40
md5sum -c inputs.md5
n=$(sed -n "$((SLURM_ARRAY_TASK_ID+1))p" cases.tsv)
source /arf/scratch/nparan/NiTiO3/NiTiO3_v0_exchange_v28/environment.sh
cd "$n"; rc=0; rc2=0
mpirun -np 56 pw.x -npool 4 -in scf.in > scf.out 2> scf.err || rc=$?
echo "pw $rc" > qe_exit_code.txt
grep -q 'convergence has been achieved' scf.out || { echo "SCF yakinsamadi" >> qe_exit_code.txt; exit 1; }
cat > projwfc.in << PJ
&projwfc
  prefix = 'pdos_$n', outdir = './work',
  ngauss = 0, degauss = 0.01, DeltaE = 0.02, filpdos = 'pdos_$n'
/
PJ
mpirun -np 56 projwfc.x -npool 4 -in projwfc.in > projwfc.out 2> projwfc.err || rc2=$?
echo "projwfc $rc2" >> qe_exit_code.txt
if [ "$rc" -eq 0 ] && [ "$rc2" -eq 0 ] && grep -q 'JOB DONE' projwfc.out; then
  find work -name '*.wfc*' -delete
  find work -path '*.save/wfc*' -delete
  echo "temizlik OK" >> qe_exit_code.txt
fi
