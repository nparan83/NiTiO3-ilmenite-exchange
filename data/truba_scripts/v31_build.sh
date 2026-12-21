#!/bin/bash
set -euo pipefail
B=${B:-/arf/scratch/nparan/NiTiO3}; S=$B/NiTiO3_v0_exchange_v28; D=$B/NiTiO3_hse_v31
for e in Ni Ti O; do test -s $B/pseudo_nc/$e.upf; grep -q "<PP_CHI" $B/pseudo_nc/$e.upf; echo "$e $(grep -m1 -o 'z_valence="[^"]*"' $B/pseudo_nc/$e.upf)"; done
test -f $S/environment.sh; test ! -e $D; mkdir -p $D/logs && cd $D; cp $S/cleanup_finished_wfc.py .
mk () {
  mkdir $1
  sed -e "s/prefix = 'v0_u661_$2'/prefix = '$1'/" -e "s#pseudo_dir = .*#pseudo_dir = '../../pseudo_nc'#" \
      -e "s/ecutwfc = 90.0/ecutwfc = 100.0/" -e "s/ecutrho = 1200.0/ecutrho = 400.0/" \
      -e "/nbnd = /d" -e "/nosym = /d" -e "/noinv = /d" \
      -e "s/Ni.pbe-n-kjpaw_psl.0.1.UPF/Ni.upf/" -e "s/Ti.pbe-spn-kjpaw_psl.1.0.0.UPF/Ti.upf/" \
      -e "s/O.pbe-n-kjpaw_psl.1.0.0.UPF/O.upf/" $S/v0_u661_$2/scf.in > $1/scf.in
  grep -q "prefix = '$1'" $1/scf.in; ! grep -q kjpaw $1/scf.in; echo $1 >> cases.tsv; }
mk nc_u661_cfg02 cfg02; mk nc_u661_cfg03 cfg03; mk nc_hse_cfg02 cfg02
f=nc_hse_cfg02/scf.in
sed -i -e '/^HUBBARD/,$d' -e '/tstress/d' -e '/tprnfor/d' -e 's/max_seconds = 6900/max_seconds = 13500/' \
  -e "/ecutrho = 400.0/a\\ input_dft = 'hse'\n nqx1 = 2, nqx2 = 2, nqx3 = 2\n ecutfock = 200.0" $f
grep -q "input_dft = 'hse'" $f; ! grep -q HUBBARD $f
sha256sum */scf.in > inputs.sha256; cat cases.tsv
grep -nE "prefix|pseudo_dir|ecut|input_dft|nqx|nosym|nbnd|max_sec|upf|HUBBARD|U Ni" nc_u661_cfg03/scf.in $f
