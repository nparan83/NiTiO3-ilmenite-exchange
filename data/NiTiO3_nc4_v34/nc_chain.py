import re, sys, pathlib
R = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/arf/scratch/nparan/NiTiO3'); Ry = 13605.693122994
loc = {'pbe': {'cfg01': 'NiTiO3_nc4_v34', 'cfg02': 'NiTiO3_ncpbe_v32', 'cfg03': 'NiTiO3_ncpbe_v32', 'cfg04': 'NiTiO3_nc4_v34'},
       'u661': {'cfg01': 'NiTiO3_nc4_v34', 'cfg02': 'NiTiO3_hse_v31', 'cfg03': 'NiTiO3_hse_v31', 'cfg04': 'NiTiO3_nc4_v34'}}
def get(d, n):
    t = (R/d/n/'scf.out').read_text(errors='replace')
    assert 'JOB DONE' in t and 'convergence has been achieved' in t, n
    blk = t.rsplit('Magnetic moment per site', 1)[1].splitlines()[1:21]
    m = [float(l.split('magn=')[1]) for l in blk]
    return float(re.findall(r'^!\s+total energy\s+=\s+(\S+) Ry', t, re.M)[-1]), [m[i] for i in (0, 1, 7, 8)], m[2], m[4]
for t in ('pbe', 'u661'):
    r = {c: get(loc[t][c], f'nc_{t}_{c}') for c in ('cfg01', 'cfg02', 'cfg03', 'cfg04')}
    for c in r: print(f'{t} {c} Ni:', ' '.join(f'{x:+.3f}' for x in r[c][1]), f'| Ti {r[c][2]:+.4f} O {r[c][3]:+.4f}')
    e1, e3, e4 = [(r[c][0] - r['cfg02'][0])*Ry/4 for c in ('cfg01', 'cfg03', 'cfg04')]
    print(f'NC {t}: FM-A={e1:+.4f} cfg03-A={e3:+.4f} cfg04-A={e4:+.4f} | J1+J5={(e1-e3-e4)/6:+.4f} J4={(e1+e3-e4)/12:+.4f} J2+3J6={(e1-e3+e4)/2:+.4f} | B_sat={2*e1/(2.23*0.0578838):.1f} T')
print('PAW U6.61: J1+J5=+0.4422 J4=+0.1892 J2+3J6=+1.4750 B_sat=40.4 T | noetron: -0.19 / +0.25 / +0.93 / 36 T')
