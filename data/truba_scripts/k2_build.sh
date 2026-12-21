#!/bin/bash
set -euo pipefail
B=/arf/scratch/nparan/NiTiO3
S=$B/NiTiO3_v0_exchange_v28
D=$B/NiTiO3_k2_v29
test -f $S/environment.sh && test -f $S/cleanup_finished_wfc.py
test ! -e $D
mkdir -p $D/logs && cd $D
cp $S/cleanup_finished_wfc.py .
for v in ti4 op6; do
  case $v in ti4) L='U Ti-3d 4.0';; op6) L='U O-2p 6.0';; esac
  for c in cfg02 cfg03; do
    n=v0_${v}_${c}
    mkdir $n
    sed "s/prefix = 'v0_u661_${c}'/prefix = '${n}'/" $S/v0_u661_${c}/scf.in > $n/scf.in
    sed -i -e '$a\' $n/scf.in
    printf '%s\n' "$L" >> $n/scf.in
    grep -q "prefix = '${n}'" $n/scf.in
    echo "$n" >> cases.tsv
  done
done
sha256sum */scf.in > inputs.sha256
cat cases.tsv; tail -4 v0_ti4_cfg02/scf.in; tail -4 v0_op6_cfg03/scf.in
