#!/bin/bash
set -euo pipefail
B=/arf/scratch/nparan/NiTiO3
S=$B/NiTiO3_v0_exchange_v28
D=$B/NiTiO3_k2_v30
test -f $S/environment.sh && test -f $S/cleanup_finished_wfc.py
test ! -e $D
mkdir -p $D/logs && cd $D
cp $S/cleanup_finished_wfc.py .
for vc in ti4:cfg01 ti4:cfg04 ti6:cfg02 ti6:cfg03; do
  v=${vc%%:*}; c=${vc##*:}; u=${v#ti}
  n=v0_${v}_${c}
  mkdir $n
  sed "s/prefix = 'v0_u661_${c}'/prefix = '${n}'/" $S/v0_u661_${c}/scf.in > $n/scf.in
  sed -i -e '$a\' $n/scf.in
  printf 'U Ti-3d %s.0\n' "$u" >> $n/scf.in
  grep -q "prefix = '${n}'" $n/scf.in
  echo "$n" >> cases.tsv
done
sha256sum */scf.in > inputs.sha256
cat cases.tsv; tail -3 v0_ti4_cfg01/scf.in; tail -3 v0_ti6_cfg03/scf.in
