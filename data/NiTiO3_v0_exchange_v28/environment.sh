#!/bin/bash
export TERM=xterm PAGER=cat MODULES_PAGER=cat LMOD_PAGER=none
NI28_RUN=$PWD
set +eu
source /etc/profile
set -euo pipefail
cd "$NI28_RUN"
module purge
module use /arf/sw/modulefiles
module load comp/oneapi/2023
set +u
if source /arf/sw/comp/oneapi/2023.0/setvars.sh intel64 --force > "logs/intel64_${SLURM_JOB_ID}.log" 2>&1; then
    printf '%s\n' 'Intel-64 setup finished.'
else
    printf '%s\n' 'Intel setup returned an issue. Checking the application path.'
fi
set -u
module load lib/hdf5/1.14.3-oneapi-2023.0 apps/espresso/7.2-oneapi-2023.0
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
module list > "logs/modules_${SLURM_JOB_ID}.txt" 2>&1
command -v mpirun pw.x > "logs/launcher_${SLURM_JOB_ID}.txt"
sha256sum "$(command -v pw.x)" > "logs/pw_${SLURM_JOB_ID}.sha256"
