import re, sys, pathlib
R = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/arf/scratch/nparan/NiTiO3'); Ry = 13605.693122994; K = 3
src = {'cfg01': 'NiTiO3_hse_v38', 'cfg02': 'NiTiO3_hse_v37', 'cfg03': 'NiTiO3_hse_v38', 'cfg04': 'NiTiO3_hse_v38'}
D = {}
for c, d in src.items():
    t = (R/d/f'nc_hse_{c}'/'scf.out').read_text(errors='replace')
    E = [float(x) for x in re.findall(r'^!+\s+total energy\s+=\s+(\S+) Ry', t, re.M)]
    dx = re.findall(r'est\. exchange err \(dexx\)\s*=\s*(\S+)', t)
    blk = t.rsplit('Magnetic moment per site', 1)[1].splitlines()[1:21]
    m = [float(l.split('magn=')[1]) for l in blk]
    D[c] = E
    print(f'{c}: n_E={len(E)} JOB_DONE={"JOB DONE" in t} dexx={dx} | Ni ' + ' '.join(f'{m[i]:+.3f}' for i in (0, 1, 7, 8)) + f' | Ti {m[2]:+.4f} O {m[4]:+.4f}')
bad = [c for c in D if len(D[c]) <= K]
if bad: sys.exit(f'DUR: {bad} icin {K}. EXX dongusu enerjisi yok (n_E <= {K})')
e1, e3, e4 = [(D[c][K] - D['cfg02'][K])*Ry/4 for c in ('cfg01', 'cfg03', 'cfg04')]
print(f'HSE (dongu {K}): FM-A={e1:+.4f} cfg03-A={e3:+.4f} cfg04-A={e4:+.4f} meV/Ni')
print(f'  J1+J5={(e1-e3-e4)/6:+.4f}  J4={(e1+e3-e4)/12:+.4f}  J2+3J6={(e1-e3+e4)/2:+.4f}  B_sat={2*e1/(2.23*0.0578838):.1f} T')
for c in ('cfg01', 'cfg03', 'cfg04'):
    if len(D[c]) > K + 1: print(f'  {c}: E(dongu {K+1}) - E(dongu {K}) = {(D[c][K+1]-D[c][K])*Ry/4:+.5f} meV/Ni')
print('NC PBE  : J1+J5=+0.9772 J4=+0.8854 J2+3J6=+4.7283 B_sat=155.6 T')
print('NC PBE+U: J1+J5=+0.2928 J4=+0.1768 J2+3J6=+1.3716 B_sat=37.7 T')
print('noetron : J1+J5=-0.19   J4=+0.25   J2+3J6=+0.93   B_sat=36.0 T (deney)')
