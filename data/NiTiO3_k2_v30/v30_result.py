import re, pathlib
Ry = 13605.693122994
R = pathlib.Path('/arf/scratch/nparan/NiTiO3')
def E(p):
    t = (R/p/'scf.out').read_text(errors='replace')
    assert 'JOB DONE' in t and 'convergence has been achieved' in t, p
    blk = t.rsplit('Magnetic moment per site', 1)[1].splitlines()[1:21]
    m = [float(l.split('magn=')[1]) for l in blk]
    print(f'{p:40s} Ni: ' + ' '.join(f'{m[i]:+.3f}' for i in (0, 1, 7, 8)) + f' | Ti {m[2]:+.4f} O {m[4]:+.4f}')
    return float(re.findall(r'^!\s+total energy\s+=\s+(\S+) Ry', t, re.M)[-1])
a = E('NiTiO3_k2_v29/v0_ti4_cfg02'); b = E('NiTiO3_k2_v29/v0_ti4_cfg03')
f = E('NiTiO3_k2_v30/v0_ti4_cfg01'); g = E('NiTiO3_k2_v30/v0_ti4_cfg04')
e1, e3, e4 = [(x - a)*Ry/4 for x in (f, b, g)]
print(f'U_Ti=4: FM-A={e1:+.4f}  cfg03-A={e3:+.4f}  cfg04-A={e4:+.4f} meV/Ni')
print(f'  J1+J5={(e1-e3-e4)/6:+.4f} (noetron -0.19)  J4={(e1+e3-e4)/12:+.4f} (+0.25)  J2+3J6={(e1-e3+e4)/2:+.4f} (+0.93)')
print(f'  Lambda={e1:.3f} meV/Ni (B_sat hedefi 2.32) -> B_sat={2*e1/(2.23*0.0578838):.1f} T (deney 36.0)')
a6 = E('NiTiO3_k2_v30/v0_ti6_cfg02'); b6 = E('NiTiO3_k2_v30/v0_ti6_cfg03')
print(f'cfg03-A vs U_Ti: 0 eV -0.1917 | 4 eV {e3:+.4f} | 6 eV {(b6-a6)*Ry/4:+.4f}  (noetron +2.07)')
