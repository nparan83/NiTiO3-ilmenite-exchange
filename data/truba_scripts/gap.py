import re, sys, pathlib
R = pathlib.Path('/arf/scratch/nparan/NiTiO3')
runs = {'PAW PBE+U 6.61': 'NiTiO3_v0_exchange_v28/v0_u661_cfg02', 'NC PBE': 'NiTiO3_ncpbe_v32/nc_pbe_cfg02',
        'NC PBE+U 6.61': 'NiTiO3_hse_v31/nc_u661_cfg02', 'NC HSE06 (dongu 3)': 'NiTiO3_hse_v37/nc_hse_cfg02'}
if len(sys.argv) > 1: runs = {a: a for a in sys.argv[1:]}
for lab, d in runs.items():
    p = pathlib.Path(d) if len(sys.argv) > 1 else R/d
    t = (p/'scf.out').read_text(errors='replace')
    blk = t.rsplit('End of self-consistent calculation', 1)[1]
    ef = float(re.search(r'the Fermi energy is\s+(\S+) ev', blk).group(1))
    ev = []
    for m in re.finditer(r'bands \(ev\):\s*\n(.*?)(?:occupation numbers|\n\s*\n\s*k =|the Fermi energy)', blk, re.S):
        ev += [float(x) for x in re.findall(r'-?\d+\.\d+', m.group(1))]
    vbm = max(e for e in ev if e < ef); cbm = min(e for e in ev if e > ef)
    print(f'{lab:22s} n_eig={len(ev):5d}  E_F={ef:8.4f}  VBM={vbm:8.4f}  CBM={cbm:8.4f}  gap={cbm-vbm:6.3f} eV')
