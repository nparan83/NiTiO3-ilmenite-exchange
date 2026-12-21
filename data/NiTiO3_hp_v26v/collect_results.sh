#!/bin/bash
set -euo pipefail
cd /arf/scratch/nparan/NiTiO3/NiTiO3_hp_v26v
array=$(cut -d';' -f1 jobid.txt)
merge=$(cut -d';' -f1 merge_jobid.txt)
fmt=JobID,State,ExitCode,ElapsedRaw,AllocCPUS,JobName%28,Cluster,Submit,Start,End,WorkDir%200
timeout 30 sacct -nP -j "$array,$merge" --format="$fmt" > accounting.psv
ids=("$merge")
for i in {0..8}; do ids+=("${array}_$i"); done
for id in "${ids[@]}"; do
    state=$(awk -F'|' -v id="$id" '$1==id {state=$2} END {print state}' accounting.psv)
    case "$state" in
        COMPLETED|FAILED|TIMEOUT|CANCELLED*|NODE_FAIL|OUT_OF_MEMORY|PREEMPTED|BOOT_FAIL|DEADLINE) ;;
        *) printf 'Wait for %s (%s).\n' "$id" "$state"; exit 1 ;;
    esac
done
shopt -s nullglob
files=(*.{json,sha256,tsv,py,sh,slurm,txt,psv} logs/*.{out,err,txt,log})
files+=(V0/merge/*.{in,out,err,dat,sha256} V0/merge/work/HP/*.dat)
for case in V0/a*q*; do
    for f in "$case"/{hp.in,hp.out,hp.err,hp_exit.txt,verification.json,diagnostic_status.txt,modules.txt,response.sha256,nscf_schema.xml} \
             "$case"/work/HP/hp_v0.dns.pert_*.dat "$case"/work/HP/hp_v0.save/data-file-schema.xml; do
        if [ -f "$f" ]; then files+=("$f"); fi
    done
done
out=NiTiO3_hp_v26v_results.tar.gz
tar -czf "$out.tmp" "${files[@]}"
mv "$out.tmp" "$out"
cat accounting.psv
if [ -f response_inventory.json ]; then
    python3 -c 'import json; r=json.load(open("response_inventory.json")); print("Validated V0 responses: %s/32" % r["verified_responses"])'
fi
printf '%s\n' "$PWD/$out"
