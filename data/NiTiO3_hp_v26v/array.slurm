#!/bin/bash
#SBATCH --job-name=nti-hp26v
#SBATCH --account=nparan
#SBATCH --partition=hamsi
#SBATCH --nodes=1
#SBATCH --ntasks=56
#SBATCH --cpus-per-task=1
#SBATCH --time=08:00:00
#SBATCH --array=0-8%4
#SBATCH --no-requeue
#SBATCH --output=logs/response_%A_%a.out
#SBATCH --error=logs/response_%A_%a.err
set -euo pipefail
cd /arf/scratch/nparan/NiTiO3/NiTiO3_hp_v26v
sha256sum -c inputs.sha256
sha256sum -c runtime.sha256
read -r task atom q < <(awk -v row="$((SLURM_ARRAY_TASK_ID + 2))" 'NR==row {print $1,$2,$3}' tasks.tsv)
test "$task" = "V0/a${atom}q${q}"
source environment.sh
hp=/arf/scratch/nparan/NiTiO3/NiTiO3_hp_v26r/rescue_u/bin/hp_cg100.x
cd "$task"
test ! -e hp.out
test ! -e work/HP
test "$(readlink -e work/hp_v0.save)" = "$(readlink -e /arf/scratch/nparan/NiTiO3/NiTiO3_hp_v23/V0/work/hp_v0.save)"
module list > modules.txt 2>&1
rc=0
mpirun "$hp" -npool 2 -ndiag 1 -in hp.in > hp.out 2> hp.err || rc=$?
printf '%s\n' "$rc" > hp_exit.txt
python3 ../../check_response.py "$atom" "$q"
