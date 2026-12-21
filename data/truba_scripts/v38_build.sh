#!/bin/bash
set -euo pipefail
B=${B:-/arf/scratch/nparan/NiTiO3}; S=$B/NiTiO3_v0_exchange_v28; R=$B/NiTiO3_hse_v37; D=$B/NiTiO3_hse_v38
test -f $R/array.slurm && test -f $R/nc_hse_cfg02/scf.in && test ! -e $D
mkdir -p $D/logs && cd $D && cp $S/cleanup_finished_wfc.py .
for c in cfg01 cfg03 cfg04; do
  n=nc_hse_$c; mkdir $n
  sed -e "s/prefix = 'v0_u661_$c'/prefix = '$n'/" -e "s#pseudo_dir = .*#pseudo_dir = '../../pseudo_nc'#" \
      -e "s/ecutwfc = 90.0/ecutwfc = 100.0/" -e "s/ecutrho = 1200.0/ecutrho = 400.0/" \
      -e "/nbnd = /d" -e "/nosym = /d" -e "/noinv = /d" -e '/tstress/d' -e '/tprnfor/d' \
      -e "s/Ni.pbe-n-kjpaw_psl.0.1.UPF/Ni.upf/" -e "s/Ti.pbe-spn-kjpaw_psl.1.0.0.UPF/Ti.upf/" \
      -e "s/O.pbe-n-kjpaw_psl.1.0.0.UPF/O.upf/" -e '/^HUBBARD/,$d' -e 's/max_seconds = 6900/max_seconds = 25000/' \
      -e "/ecutrho = 400.0/a\\ input_dft = 'hse'\n nqx1 = 2, nqx2 = 2, nqx3 = 2\n ecutfock = 200.0" \
      -e "/conv_thr = /a\\ exx_maxstep = 5" $S/v0_u661_$c/scf.in > $n/scf.in
  echo $n >> cases.tsv
  echo "== $n vs A (v37), farklar:"; diff $n/scf.in $R/nc_hse_cfg02/scf.in | grep '^[<>]' | grep -vE "prefix|max_seconds|exx_maxstep" || true
done
sha256sum */scf.in > inputs.sha256
sed -e 's/NiTiO3_hse_v37/NiTiO3_hse_v38/g' -e 's/nti-hse37/nti-hse38/' -e 's/--time=07:00:00/--time=09:00:00/' -e 's/--array=0-0/--array=0-2%3/' $R/array.slurm > array.slurm
grep -E "job-name|nodes=|ntasks|time=|array=|PROVIDER|PLACEMENT|mpirun|cd /arf" array.slurm; cat cases.tsv
