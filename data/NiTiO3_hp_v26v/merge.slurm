#!/bin/bash
#SBATCH --job-name=nti-hp26vm
#SBATCH --account=nparan
#SBATCH --partition=hamsi
#SBATCH --nodes=1
#SBATCH --ntasks=56
#SBATCH --cpus-per-task=1
#SBATCH --time=00:10:00
#SBATCH --no-requeue
#SBATCH --output=logs/merge_%j.out
#SBATCH --error=logs/merge_%j.err
set -euo pipefail
cd /arf/scratch/nparan/NiTiO3/NiTiO3_hp_v26v
sha256sum -c inputs.sha256
sha256sum -c runtime.sha256
python3 gather.py
source environment.sh
hp=/arf/scratch/nparan/NiTiO3/NiTiO3_hp_v26r/rescue_u/bin/hp_cg100.x
cd V0/merge
for atom in 1 2 3 4; do
    stage=sum_a$atom
    mpirun "$hp" -npool 2 -in "$stage.in" > "$stage.out" 2> "$stage.err"
    grep -Fq 'JOB DONE.' "$stage.out"
    test -s "work/HP/hp_v0.chi.pert_$atom.dat"
done
mpirun "$hp" -npool 2 -in compute.in > compute.out 2> compute.err
grep -Fq 'JOB DONE.' compute.out
test -s hp_v0.Hubbard_parameters.dat
sha256sum work/HP/hp_v0.chi*.dat hp_v0.Hubbard_parameters.dat > merge_outputs.sha256
