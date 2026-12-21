#!/bin/bash
set -euo pipefail
cd /arf/scratch/nparan/NiTiO3
run=NiTiO3_mapping_v15r
job=$(cut -d';' -f1 "$run/jobid.txt")
sacct -nP -j "$job" --format=JobID,State,ExitCode,ElapsedRaw,AllocCPUS \
    > "$run/accounting.psv"
shopt -s nullglob
files=("$run"/{jobid.txt,accounting.psv,inputs.sha256,v13_source.sha256,source_jobid.txt})
files+=("$run"/{v4_source.in,cases.tsv,map15r.slurm,build_map15.py,map15r_checkpoints.txt})
files+=("$run"/slurm_*.{out,err} "$run"/*/scf.in "$run"/*/checkpoint_before.xml)
files+=("$run"/*/scf.out "$run"/*/scf.err "$run"/*/qe_exit_code.txt)
files+=("$run"/*/modules.txt "$run"/*/work/*.save/data-file-schema.xml)
tar -czf "$run/NiTiO3_mapping_v15r_results.tar.gz.tmp" "${files[@]}"
mv "$run/NiTiO3_mapping_v15r_results.tar.gz.tmp" "$run/NiTiO3_mapping_v15r_results.tar.gz"
printf '%s\n' "$PWD/$run/NiTiO3_mapping_v15r_results.tar.gz"
