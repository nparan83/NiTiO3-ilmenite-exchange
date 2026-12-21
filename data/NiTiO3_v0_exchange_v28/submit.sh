#!/bin/bash
set -euo pipefail
cd /arf/scratch/nparan/NiTiO3/NiTiO3_v0_exchange_v28
exec 9> .submit.lock
flock -n 9
if [ ! -s jobid.txt ] && [ -s jobid.tmp ]; then mv jobid.tmp jobid.txt; fi
if [ -s jobid.txt ]; then cat jobid.txt; exit 0; fi
sha256sum -c inputs.sha256
sha256sum -c pseudo.sha256
bash -n array.slurm
active=$(timeout 20 squeue -h -u "$USER" -n nti-v0ex28 -o '%i %T')
if [ -n "$active" ]; then printf 'Existing V28 jobs\n%s\n' "$active"; exit 1; fi
mkdir -p logs
sbatch_bin=$(command -v sbatch)
/usr/bin/env -i HOME="$HOME" USER="$USER" LOGNAME="$USER" SHELL=/bin/bash PATH=/usr/bin:/bin \
    TERM=xterm "$sbatch_bin" --parsable --export=ALL --chdir="$PWD" array.slurm > jobid.tmp
mv jobid.tmp jobid.txt
cat jobid.txt
