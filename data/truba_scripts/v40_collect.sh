#!/bin/bash
# v40 sonuc toplama — yalniz NiTiO3_pdos_v40 icinde calisir
D=/arf/scratch/nparan/NiTiO3/NiTiO3_pdos_v40
cd "$D" 2>/dev/null || { echo "HATA: $D yok — once v40_build.sh ve sbatch"; exit 1; }
sacct -n -X --name=v40pdos -S 2026-11-28 --format=JobID%18,State,Elapsed,AllocCPUS,CPUTimeRAW
sacct -n -X --name=v40pdos -S 2026-11-28 --format=CPUTimeRAW | awk '{s+=$1} END{printf "%.2f cekirdek-saat\n", s/3600}'
for c in u661 uti4 uo6; do echo "== $c"; cat $c/qe_exit_code.txt 2>/dev/null || echo "(henuz yok)"; done
grep -E 'number of k points|Kohn-Sham states|convergence has been|PWSCF.*WALL' {u661,uti4,uo6}/scf.out
ls {u661,uti4,uo6}/pdos_*pdos_atm* >/dev/null 2>&1 || { echo "HATA: PDOS dosyalari yok"; exit 1; }
python3 ../pdos_an.py | tee v40_result.txt
tar czf /arf/scratch/nparan/NiTiO3/v40_pdos.tar.gz v40_result.txt {u661,uti4,uo6}/pdos_* {u661,uti4,uo6}/projwfc.in {u661,uti4,uo6}/scf.in
ls -lh /arf/scratch/nparan/NiTiO3/v40_pdos.tar.gz; du -sh "$D"
