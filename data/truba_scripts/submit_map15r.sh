#!/bin/bash
set -euo pipefail
cd /arf/scratch/nparan/NiTiO3
old=$PWD/NiTiO3_mapping_v15
run=$PWD/NiTiO3_mapping_v15r
exec 9> .map15r.lock
flock -n 9
for f in "$run/jobid.txt" "$run/jobid.tmp"; do
    if [ -s "$f" ]; then cat "$f"; exit 0; fi
done
test "$(cut -d';' -f1 "$old/jobid.txt")" = 6940741
test "$(sha256sum "$old/inputs.sha256" | cut -d' ' -f1)" = \
    36d24c4deedcfaeb3cb170da244c00618b9ce3712ca71242bb9e811b621d3347
(cd "$old" && sha256sum -c inputs.sha256)
fail() { printf 'Checkpoint kontrolu: %s\n' "$1" >&2; exit 1; }
shopt -s nullglob
while read -r task iteration k digest; do
    p="$old/$task/work/$task"
    s="$p.save"
    test "$(cat "$old/$task/qe_exit_code.txt")" = 255 || fail "$task exit"
    wfc=("$p".wfc*)
    test "${#wfc[@]}" -eq 56 || fail "$task wavefunctions"
    for f in "$s"/{data-file-schema.xml,occup.txt,paw.txt} "$p.restart_scf" "${wfc[@]}"; do
        test -s "$f" || fail "$f"
    done
    read -r saved _ < "$p.restart_scf"
    test "$saved" = "$iteration" || fail "$task SCF iteration"
    if [ "$k" = 1 ]; then test -s "$p.restart_k" || fail "$p.restart_k"; fi
    test -s "$s/charge-density.hdf5" || test -s "$s/charge-density.dat" || fail "$task density"
    printf '%s  %s\n' "$digest" "$s/data-file-schema.xml" | sha256sum -c -
done < map15r_checkpoints.txt
mkdir -p "$run"
cp "$old"/{v4_source.in,v13_source.sha256,build_map15.py} "$run/"
cp "$old/jobid.txt" "$run/source_jobid.txt"
cp map15r_checkpoints.txt "$run/"
printf 'case\tconfiguration\tvariant\n' > "$run/cases.tsv"
while read -r task iteration k digest; do
    d="$run/$task"
    mkdir -p "$d"
    test ! -e "$d/scf.out"
    if [ ! -L "$d/work" ]; then ln -s "$old/$task/work" "$d/work"; fi
    test "$(readlink "$d/work")" = "$old/$task/work"
    cp "$d/work/$task.save/data-file-schema.xml" "$d/checkpoint_before.xml"
    sed -e "s/from_scratch/restart/" -e "/^ starting[wp]/s/'[^']*'/'file'/" \
        -e 's/max_seconds = 8400/max_seconds = 13800/' "$old/$task/scf.in" > "$d/scf.in"
    printf '%s\t%s\t%s\n' "$task" "${task#*_}" "${task%%_*}" >> "$run/cases.tsv"
done < map15r_checkpoints.txt
sed -e 's/nti-map15/nti-map15r/' -e 's/02:30:00/04:00:00/' -e 's/0-11%4/0-9%4/' \
    -e 's/^mkdir -p work$/test -d work/' \
    -e '/^test "$rc" -eq 0$/a grep -Fq "Calculation restarted from scf iteration #" scf.out' \
    "$old/map15.slurm" > "$run/map15r.slurm"
cd "$run"
bash -n map15r.slurm
sha256sum */scf.in */checkpoint_before.xml v4_source.in v13_source.sha256 \
    source_jobid.txt cases.tsv map15r.slurm build_map15.py map15r_checkpoints.txt > inputs.sha256
sha256sum -c inputs.sha256
sbatch --parsable map15r.slurm > jobid.tmp
mv jobid.tmp jobid.txt
cat jobid.txt
