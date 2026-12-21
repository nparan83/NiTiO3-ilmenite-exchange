#!/bin/bash
set -euo pipefail
cd /arf/scratch/nparan/NiTiO3
old=NiTiO3_mapping_v15
run=NiTiO3_mapping_v19
exec 9> .map19.lock
flock -n 9
for f in "$run/jobid.txt" "$run/jobid.tmp"; do
    if [ -s "$f" ]; then cat "$f"; exit 0; fi
done
test "$(cut -d';' -f1 "$old/jobid.txt")" = 6940741
manifest=36d24c4deedcfaeb3cb170da244c00618b9ce3712ca71242bb9e811b621d3347
v13=468cdb4c955f64d9c093176f37cd7b9652e09856e1305c8aff68774b848c0b0d
(
    cd "$old"
    printf '%s  %s\n' "$manifest" inputs.sha256 "$v13" v13_source.sha256 | sha256sum -c -
    sha256sum -c inputs.sha256
    grep '/pseudo/' v13_source.sha256 | sha256sum -c -
)
bash -n map19.slurm
python3 build_map19.py
cp build_map19.py map19_cases.tsv map19.slurm "$run/"
cp "$old/mesh_cfg_02/scf.in" "$run/template.in"
cp "$old/v13_source.sha256" "$run/"
cp "$old/jobid.txt" "$run/source_jobid.txt"
cd "$run"
sha256sum */scf.in cases.tsv map19_cases.tsv map19.slurm build_map19.py \
    template.in source_jobid.txt v13_source.sha256 > inputs.sha256
sha256sum -c inputs.sha256
sbatch --parsable map19.slurm > jobid.tmp
mv jobid.tmp jobid.txt
cat jobid.txt
