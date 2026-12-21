#!/bin/bash
set -euo pipefail
cd /arf/scratch/nparan/NiTiO3/NiTiO3_hp_v26v
exec 9> .submit.lock
flock -n 9
for f in jobid.txt merge_jobid.txt; do
    if [ ! -s "$f" ] && [ -s "$f.tmp" ]; then mv "$f.tmp" "$f"; fi
done
if [ -s jobid.txt ] && [ -s merge_jobid.txt ]; then
    printf 'Array: %s\nMerge: %s\n' "$(cat jobid.txt)" "$(cat merge_jobid.txt)"
    exit 0
fi
sha256sum -c inputs.sha256
sha256sum -c runtime.sha256
for f in array.slurm merge.slurm environment.sh collect_results.sh; do bash -n "$f"; done
if [ ! -s jobid.txt ]; then
    active=$(timeout 20 squeue -h -u "$USER" -n nti-hp26v,nti-hp26vm -o '%i %j %T')
    if [ -n "$active" ]; then printf 'Existing V26v jobs\n%s\n' "$active"; exit 1; fi
    python3 prepare.py
fi
sbatch_bin=$(command -v sbatch)
if [ ! -s jobid.txt ]; then
    /usr/bin/env -i HOME="$HOME" USER="$USER" LOGNAME="$USER" SHELL=/bin/bash PATH=/usr/bin:/bin \
        TERM=xterm "$sbatch_bin" --parsable --export=ALL --chdir="$PWD" array.slurm > jobid.txt.tmp
    mv jobid.txt.tmp jobid.txt
fi
printf 'Array: %s\n' "$(cat jobid.txt)"
if [ ! -s merge_jobid.txt ]; then
    active=$(timeout 20 squeue -h -u "$USER" -n nti-hp26vm -o '%i %j %T')
    if [ -n "$active" ]; then printf 'Existing V26v merge\n%s\n' "$active"; exit 1; fi
    array=$(cut -d';' -f1 jobid.txt)
    /usr/bin/env -i HOME="$HOME" USER="$USER" LOGNAME="$USER" SHELL=/bin/bash PATH=/usr/bin:/bin \
        TERM=xterm "$sbatch_bin" --parsable --export=ALL --chdir="$PWD" \
        --dependency="afterany:$array" --kill-on-invalid-dep=yes merge.slurm > merge_jobid.txt.tmp
    mv merge_jobid.txt.tmp merge_jobid.txt
fi
printf 'Merge: %s\n' "$(cat merge_jobid.txt)"
