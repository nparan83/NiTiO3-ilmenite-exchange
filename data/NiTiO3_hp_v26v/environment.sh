#!/bin/bash
# Load the previously linked Intel-64 stack inside the allocated batch job.
export TERM=xterm PAGER=cat MODULES_PAGER=cat LMOD_PAGER=none
NI26S_RUN=$PWD
set +eu
source /etc/profile
set -euo pipefail
cd "$NI26S_RUN"
module purge
module use /arf/sw/modulefiles
module load comp/oneapi/2023
set +u
if source /arf/sw/comp/oneapi/2023.0/setvars.sh intel64 --force > "logs/intel64_${SLURM_JOB_ID}.log" 2>&1; then
    printf '%s\n' 'Intel-64 setup finished.'
else
    printf '%s\n' 'Intel setup returned an issue. The compiler/link test will check this environment.'
fi
set -u
module load lib/hdf5/1.14.3-oneapi-2023.0
export NI26R_MPIIFORT="$(type -P mpiifort)"
export NI26R_IFORT="$(type -P ifort)"
export NI26R_ICC="$(type -P icc)"
for compiler in "$NI26R_MPIIFORT" "$NI26R_IFORT" "$NI26R_ICC"; do
    test -x "$compiler"
done
printf 'MPIIFORT=%s\nIFORT=%s\nICC=%s\n' "$NI26R_MPIIFORT" "$NI26R_IFORT" "$NI26R_ICC" > "logs/compiler_paths_${SLURM_JOB_ID}.txt"
export PATH="$PWD/compiler64:$PATH"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
module list > "logs/modules_${SLURM_JOB_ID}.txt" 2>&1
test "$(command -v mpiifort)" = "$PWD/compiler64/mpiifort"
command -v mpirun
