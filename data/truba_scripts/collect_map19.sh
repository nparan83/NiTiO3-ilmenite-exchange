#!/bin/bash
set -euo pipefail
cd /arf/scratch/nparan/NiTiO3
run=NiTiO3_mapping_v19
job=$(cut -d';' -f1 "$run/jobid.txt")
fmt=JobID,State,ExitCode,ElapsedRaw,AllocCPUS,JobName%28,Cluster,Submit,Start,End,WorkDir%200
sacct -nP -j "$job" --format="$fmt" > "$run/accounting.psv"
shopt -s nullglob
files=("$run"/{jobid.txt,accounting.psv,inputs.sha256,v13_source.sha256})
files+=("$run"/{cases.tsv,map19_cases.tsv,map19.slurm,build_map19.py,template.in,source_jobid.txt})
files+=("$run"/slurm_*.{out,err} "$run"/*/scf.in)
files+=("$run"/*/{scf.out,scf.err,qe_exit_code.txt,modules.txt})
files+=("$run"/*/work/*.save/data-file-schema.xml)
out=$run/NiTiO3_mapping_v19_results.tar.gz
tar -czf "$out.tmp" "${files[@]}"
mv "$out.tmp" "$out"
cat "$run/accounting.psv"
printf '%s\n' "$PWD/$out"
