import re, sys, pathlib
for f in sys.argv[1:]:
    p = pathlib.Path(f); t = p.read_text(errors='replace')
    q = p.parent / 'scf.in'; i = q.read_text(errors='replace') if q.exists() else ''
    us = ' '.join(f'{a}={b}' for a, b in re.findall(r'^\s*U\s+(\S+)\s+(\S+)', i, re.M))
    pos = i.split('ATOMIC_POSITIONS')[1] if 'ATOMIC_POSITIONS' in i else ''
    sp = re.findall(r'^\s*([A-Z][a-z]?\d*)\s+-?\d+\.\d+\s+-?\d+\.\d+\s+-?\d+\.\d+', pos, re.M)
    if 'End of self-consistent calculation' not in t: print(f'{f}: SCF bitmemis'); continue
    last = t.rsplit('End of self-consistent calculation', 1)[1]
    E = re.findall(r'^!\s+total energy\s+=\s+(\S+)', last, re.M)
    H = re.findall(r'Hubbard energy\s+=\s+(\S+)', last)
    mb = t.rsplit('Magnetic moment per site', 1)[-1]
    m = [float(x) for x in re.findall(r'magn[=:]\s*(-?\d+\.\d+)', mb)][:len(sp)]
    ti = [x for s, x in zip(sp, m) if s.startswith('Ti')]
    ni = [x for s, x in zip(sp, m) if s.startswith('Ni')]
    print(f'{f}\n   U[{us}]  E={E[-1] if E else "?"} Ry  E_Hub={H[-1] if H else "?"} Ry')
    print('   Ni m:', ' '.join(f'{x:+.3f}' for x in ni), '| Ti m:', ' '.join(f'{x:+.4f}' for x in ti), f'| sum|Ti|={sum(map(abs, ti)):.4f}')
