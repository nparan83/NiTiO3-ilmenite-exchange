#!/bin/bash
set -euo pipefail
cd /arf/scratch/nparan/NiTiO3
run=NiTiO3_v0_exchange_v28
job=$(cut -d';' -f1 "$run/jobid.txt")
fmt=JobID,State,ExitCode,ElapsedRaw,AllocCPUS,JobName%28,Cluster,Submit,Start,End,WorkDir%200
sacct -nP -j "$job" --format="$fmt" > "$run/accounting.psv"
for index in 0 1 2 3; do
    id="$job"_"$index"
    state=$(awk -F'|' -v id="$id" '$1==id {print $2; exit}' "$run/accounting.psv")
    case "$state" in
        COMPLETED|FAILED|TIMEOUT|CANCELLED*|NODE_FAIL|OUT_OF_MEMORY|PREEMPTED|BOOT_FAIL|DEADLINE) ;;
        *) printf 'Wait for %s (%s).\n' "$id" "$state"; exit 1 ;;
    esac
done
shopt -s nullglob
files=("$run"/{jobid.txt,accounting.psv,inputs.sha256,pseudo.sha256,cases.tsv,source.json})
files+=("$run"/{array.slurm,environment.sh,submit.sh,collect_results.sh,check_final.py,cleanup_finished_wfc.py})
files+=("$run"/logs/* "$run"/*/scf.in)
files+=("$run"/*/{scf.out,scf.err,qe_exit_code.txt,verification.log,verification.json,cleanup.log})
files+=("$run"/*/work/*.save/data-file-schema.xml)
out=$run/NiTiO3_v0_exchange_v28_results.tar.gz
tar -czf "$out.tmp" "${files[@]}"
mv "$out.tmp" "$out"
cat "$run/accounting.psv"
printf '%s\n' "$PWD/$out"
