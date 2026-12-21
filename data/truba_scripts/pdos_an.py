import glob, re, sys, subprocess, numpy as np
tz = getattr(np, 'trapezoid', None) or np.trapz
cases = sys.argv[1:] or ['u661', 'uti4', 'uo6']
def edges(d):
    o = subprocess.run(['python3', '../gap.py', d], capture_output=True, text=True).stdout
    m = re.search(r'VBM=\s*(\S+)\s+CBM=\s*(\S+)', o)
    return float(m.group(1)), float(m.group(2))
def pd(d, at, orb):
    fs = sorted(glob.glob(f'{d}/pdos_{d}.pdos_atm#*({at}*)_wfc#*({orb})'))
    a = [np.loadtxt(f) for f in fs]
    return a[0][:, 0], sum(x[:, 1] + x[:, 2] for x in a), len(fs)
def st(E, p, lo, hi):
    w = (E > lo) & (E < hi); n = tz(p[w], E[w])
    return n, tz(E[w] * p[w], E[w]) / n
print('kur   aralik VBM(eV) | Ti-d bos merkez/agr | Ni-d bos merkez/agr | Ni-Ti | O-p dolu | Ti-d dolu agr | CBM+0.5 Ti/Ni/O % | Lowdin Ti-d Ni-d O-p spill | dosya')
for d in cases:
    vbm, cbm = edges(d); g = cbm - vbm; mid = g / 2
    E, ti, a1 = pd(d, 'Ti', 'd'); _, ni, a2 = pd(d, 'Ni', 'd'); _, op, a3 = pd(d, 'O', 'p')
    E = E - vbm
    tiN, tiC = st(E, ti, mid, mid + 10); niN, niC = st(E, ni, mid, mid + 10)
    _, opC = st(E, op, -10, mid); tiV, _ = st(E, ti, -10, mid)
    f = np.array([st(E, x, g - 0.05, g + 0.5)[0] for x in (ti, ni, op)]); f = 100 * f / f.sum()
    t = open(f'{d}/projwfc.out').read()
    sp = dict(re.findall(r'atom\s+(\d+)\s+\((\w+)\s*\)', t)); L = {'Ti': [], 'Ni': [], 'O': []}
    for a, rest in re.findall(r'Atom #\s*(\d+): total charge =\s*[\d.]+,(.*)', t):
        k = sp[a].rstrip('0123456789')
        m = re.search(r'\b%s =\s*([\d.]+)' % ('p' if k == 'O' else 'd'), rest)
        if k in L and m: L[k].append(float(m.group(1)))
    sl = re.search(r'Spilling Parameter:\s*(\S+)', t).group(1)
    print(f'{d:5s} {g:6.3f} {vbm:8.4f} | {tiC:7.3f} {tiN:6.2f} | {niC:7.3f} {niN:6.2f} | {niC - tiC:+6.3f} | {opC:7.3f} | {tiV:6.2f} | '
          f'{f[0]:3.0f}/{f[1]:3.0f}/{f[2]:3.0f} | {np.mean(L["Ti"]):.3f} {np.mean(L["Ni"]):.3f} {np.mean(L["O"]):.3f} {sl} | {a1}/{a2}/{a3}')
