import re, sys, pathlib
Ry = 13605.693122994
D = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/arf/scratch/nparan/NiTiO3/NiTiO3_hse_v31')
def info(n):
    t = (D/n/'scf.out').read_text(errors='replace')
    ok = 'JOB DONE' in t and 'convergence has been achieved' in t
    E = re.findall(r'^!+\s+total energy\s+=\s+(\S+) Ry', t, re.M)
    wall = re.findall(r'PWSCF\s+:.*CPU\s+(.*)WALL', t)
    nk = re.findall(r'number of k points=\s+(\d+)', t)
    print(f'{n}: {"OK" if ok else "BITMEDI"} | nk={nk[:1]} | wall={wall[-1:]} | E_son={E[-1:]}')
    return t, (float(E[-1]) if ok and E else None)
_, a = info('nc_u661_cfg02'); _, b = info('nc_u661_cfg03')
if a and b: print(f'NC PBE+U cfg03-A = {(b-a)*Ry/4:+.4f} meV/Ni  (PAW: -0.1917; kabul araligi +-0.15)')
t, _ = info('nc_hse_cfg02')
parts = t.split('EXX: now go back to refine exchange calculation')
cpu = lambda s: [float(x) for x in re.findall(r'total cpu time spent up to now is\s+(\S+) secs', s)]
print(f'HSE: tamamlanan dis EXX dongusu = {len(parts)-1}')
for i, p in enumerate(parts[:-1]):
    c = cpu(p); print(f'  dongu {i}: bitis cpu = {c[-1] if c else "?"} s')
for m in re.findall(r'est\. exchange err \(dexx\)\s*=\s*(\S+)', t): print('  dexx =', m)
c = cpu(t); print(f'  son cpu damgasi = {c[-1] if c else "?"} s')
