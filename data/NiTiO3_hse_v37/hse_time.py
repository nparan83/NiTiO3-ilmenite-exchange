import re, pathlib
t = pathlib.Path('/arf/scratch/nparan/NiTiO3/NiTiO3_hse_v37/nc_hse_cfg02/scf.out').read_text(errors='replace')
cpu = lambda s: [float(x) for x in re.findall(r'total cpu time spent up to now is\s+(\S+) secs', s)]
parts = t.split('EXX: now go back to refine exchange calculation')
print('JOB DONE:', 'JOB DONE' in t, '| PBE iter:', parts[0].count('iteration #'), '| tamamlanan dis EXX dongusu:', len(parts) - 1)
for i, p in enumerate(parts[:-1]):
    c = cpu(p); print(f'  dongu {i} sonu cpu = {c[-1] if c else "?"} s')
for m in re.findall(r'est\. exchange err \(dexx\)\s*=\s*(\S+)', t): print('  dexx =', m)
E = re.findall(r'^!+\s+total energy\s+=\s+(\S+) Ry', t, re.M); c = cpu(t)
print('  son E =', E[-1:], '| son cpu =', c[-1] if c else '?', 's')
print('  wall:', re.findall(r'PWSCF\s+:.*WALL', t)[-1:])
