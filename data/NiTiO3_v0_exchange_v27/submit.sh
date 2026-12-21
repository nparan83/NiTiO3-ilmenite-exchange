#!/bin/bash
set -euo pipefail
cd /arf/scratch/nparan/NiTiO3/NiTiO3_v0_exchange_v27
exec 9> .submit.lock
flock -n 9
for f in jobid.txt jobid.tmp; do
    if [ -s "$f" ]; then cat "$f"; exit 0; fi
done
sha256sum -c inputs.sha256
sha256sum -c pseudo.sha256
bash -n pair.slurm
sbatch --parsable pair.slurm > jobid.tmp
mv jobid.tmp jobid.txt
cat jobid.txt
