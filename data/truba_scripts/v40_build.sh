#!/bin/bash
# v40: A-tipi PDOS — PAW PBE+U (U_Ni 6.61) / +U_Ti-3d 4 / +U_O-2p 6 ; kaynak V28 cfg02
set -euo pipefail
R=/arf/scratch/nparan/NiTiO3
S=$R/NiTiO3_v0_exchange_v28/v0_u661_cfg02
D=$R/NiTiO3_pdos_v40
mkdir -p $D/logs && cd $D
pd=$(grep -oP "pseudo_dir\s*=\s*['\"]\K[^'\"]+" $S/scf.in) || { echo "pseudo_dir yok"; exit 1; }
pd=$(cd $S && realpath "$pd")
ti=$(grep -oP '^\s*\KTi\S*(?=\s+[0-9.]+\s+\S+\.(upf|UPF))' $S/scf.in) || { echo "Ti turu yok"; exit 1; }
ox=$(grep -oP '^\s*\KO\S*(?=\s+[0-9.]+\s+\S+\.(upf|UPF))' $S/scf.in) || { echo "O turu yok"; exit 1; }
printf 'u661\nuti4\nuo6\n' > cases.tsv
for c in u661 uti4 uo6; do
  mkdir -p $c
  sed -E -e "s#pseudo_dir\s*=\s*['\"][^'\"]*['\"]#pseudo_dir = '$pd'#" \
    -e "s#prefix\s*=\s*['\"][^'\"]*['\"]#prefix = 'pdos_$c'#" \
    -e "s#outdir\s*=\s*['\"][^'\"]*['\"]#outdir = './work'#" \
    -e 's/(nosym|noinv|tstress|tprnfor)\s*=\s*\.[a-zA-Z]+\.\s*,?//g' \
    -e 's/nbnd\s*=\s*[0-9]+/nbnd = 130/' $S/scf.in > $c/scf.in
  grep -q nbnd $c/scf.in || sed -i '/^ *&system/I a\  nbnd = 130,' $c/scf.in
  grep -q outdir $c/scf.in || sed -i "/^ *&control/I a\  outdir = './work'," $c/scf.in
  grep -q prefix $c/scf.in || sed -i "/^ *&control/I a\  prefix = 'pdos_$c'," $c/scf.in
done
for s in $ti; do sed -i "/^ *HUBBARD/I a U $s-3d 4.0" uti4/scf.in; done
for s in $ox; do sed -i "/^ *HUBBARD/I a U $s-2p 6.0" uo6/scf.in; done
for c in u661 uti4 uo6; do echo "== $c"; diff $S/scf.in $c/scf.in || true; done
echo "Ti turleri: $ti | O turleri: $ox | pseudo: $pd"
grep -E 'number of k points|PWSCF.*WALL' $S/scf.out | tail -2
md5sum */scf.in > inputs.md5
