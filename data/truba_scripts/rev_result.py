import re, pathlib, sys
R = pathlib.Path('/arf/scratch/nparan/NiTiO3'); Ry = 13605.693122994; gmu = 2.23*0.0578838
def out(p): return (R/p/'scf.out').read_text(errors='replace')
def E(p, k=-1):
    t = out(p); assert 'convergence has been achieved' in t, p
    return [float(x) for x in re.findall(r'^!+\s+total energy\s+=\s+(\S+) Ry', t, re.M)][k]
def mom(p):
    b = out(p).rsplit('Magnetic moment per site', 1)[1].splitlines()[1:21]; m = [float(l.split('magn=')[1]) for l in b]
    return ' '.join(f'{m[i]:+.3f}' for i in (0, 1, 7, 8)) + f' | Ti {m[2]:+.4f} O {m[4]:+.4f}'
def quad(lbl, p, k=-1):
    e = {c: E(p[c], k) for c in p}; e1, e3, e4 = [(e[c]-e['cfg02'])*Ry/4 for c in ('cfg01', 'cfg03', 'cfg04')]
    print(f'{lbl:18s} FM-A={e1:+.4f} N1-A={e3:+.4f} N2-A={e4:+.4f} | J1+J5={(e1-e3-e4)/6:+.4f} J4={(e1+e3-e4)/12:+.4f}'
          f' J2+3J6={(e1-e3+e4)/2:+.4f} | Bsat(A)={2*e1/gmu:.1f} T')
def g_ti(p):  # 1/2 sum_{Ti,spin} Tr[n(1-n)] from the last printed occupation matrices
    t = out(p); g = 0.0
    for at in (3, 4, 10, 11):
        i = [m.end() for m in re.finditer(rf'Tr\[ns\(\s*{at}\)\]', t)][-1]; j = t.find('Tr[ns(', i); ch = t[i:j if j > 0 else None]
        mats = [ch[m.end():].split('\n')[1:6] for m in re.finditer(r'occupation matrix ns', ch)][:2]; assert len(mats) == 2, (p, at)
        for M in mats:
            n = [[float(x) for x in l.split()] for l in M]; assert all(len(r) == 5 for r in n), (p, at)
            g += 0.5*(sum(n[k][k] for k in range(5)) - sum(x*x for r in n for x in r))
    return g
A28, V29, V30, V41 = 'NiTiO3_v0_exchange_v28', 'NiTiO3_k2_v29', 'NiTiO3_k2_v30', 'NiTiO3_rev_v41'
C = ('cfg01', 'cfg02', 'cfg03', 'cfg04')
print('== PAW four-state sets (meV/Ni, meV, T)')
quad('U6.61', {c: f'{A28}/v0_u661_{c}' for c in C})
quad('U6.61+Ti2', {c: f'{V41}/r_ti2_{c}' for c in C})
quad('U6.61+Ti4', {'cfg01': f'{V30}/v0_ti4_cfg01', 'cfg02': f'{V29}/v0_ti4_cfg02', 'cfg03': f'{V29}/v0_ti4_cfg03', 'cfg04': f'{V30}/v0_ti4_cfg04'})
quad('U6.61+Ti6', {'cfg01': f'{V41}/r_ti6_cfg01', 'cfg02': f'{V30}/v0_ti6_cfg02', 'cfg03': f'{V30}/v0_ti6_cfg03', 'cfg04': f'{V41}/r_ti6_cfg04'})
quad('U6.61+O6', {'cfg01': f'{V41}/r_op6_cfg01', 'cfg02': f'{V29}/v0_op6_cfg02', 'cfg03': f'{V29}/v0_op6_cfg03', 'cfg04': f'{V41}/r_op6_cfg04'})
quad('U5.0+Ti4', {c: f'{V41}/r_n5ti4_{c}' for c in C})
quad('NC U5.0', {c: f'NiTiO3_rev_v42/nc_u5_{c}' for c in C})
for c in C: print('  moments', c, 'Ti2', mom(f'{V41}/r_ti2_{c}'), '|| U5Ti4', mom(f'{V41}/r_n5ti4_{c}'))
try:
  print('== Hellmann-Feynman: g_Ti(N1)-g_Ti(A) vs U_Ti; integral vs total-energy change (meV/Ni)')
  pts = [(0.01, f'{V41}/r_ti001'), (2.0, f'{V41}/r_ti2'), (4.0, f'{V29}/v0_ti4'), (6.0, f'{V30}/v0_ti6')]
  d = [(u, g_ti(f'{p}_cfg03') - g_ti(f'{p}_cfg02'), (E(f'{p}_cfg03') - E(f'{p}_cfg02'))*Ry/4) for u, p in pts]
  for u, dg, de in d: print(f'  U_Ti={u:5.2f}  dg={dg:+.6f}  N1-A={de:+.4f}')
  tr = lambda n: sum((d[i+1][0]-d[i][0])*(d[i+1][1]+d[i][1])/2 for i in range(n))*1000/4
  print(f'  0->4: int dg dU = {tr(2):+.4f}  vs  dE = {d[2][2]-d[0][2]:+.4f} | 0->6: {tr(3):+.4f} vs {d[3][2]-d[0][2]:+.4f}')
except Exception as ex: print('  HF block failed:', ex)
print('== HSE06 ecutfock test (nqx=1x1x1) and production loops (nqx=2x2x2)')
for f in (200, 400):
    for k in (3, -1): quad(f'HSE q1 f{f} k{k}', {c: f'NiTiO3_rev_v43/hq1_f{f}_{c}' for c in C}, k)
src = {'cfg01': 'NiTiO3_hse_v38', 'cfg02': 'NiTiO3_hse_v37', 'cfg03': 'NiTiO3_hse_v38', 'cfg04': 'NiTiO3_hse_v38'}
for k in (1, 2, 3): quad(f'HSE q2 loop{k}', {c: f'{src[c]}/nc_hse_{c}' for c in C}, k)
