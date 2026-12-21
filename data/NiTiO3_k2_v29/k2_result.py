import re, pathlib
Ry = 13605.693122994
base = pathlib.Path('/arf/scratch/nparan/NiTiO3/NiTiO3_k2_v29')
def get(n):
    t = (base/n/'scf.out').read_text(errors='replace')
    assert 'JOB DONE' in t and 'convergence has been achieved' in t, n
    E = float(re.findall(r'^!\s+total energy\s+=\s+(\S+) Ry', t, re.M)[-1])
    blk = t.rsplit('Magnetic moment per site', 1)[1].splitlines()[1:21]
    m = [float(l.split('magn=')[1]) for l in blk]
    return E, [m[i] for i in (0, 1, 7, 8)], m[2], m[4]
for v in ('ti4', 'op6'):
    Ea, ma, ta, oa = get(f'v0_{v}_cfg02'); Eb, mb, tb, ob = get(f'v0_{v}_cfg03')
    print(f'{v}: E(cfg03)-E(A) = {(Eb-Ea)*Ry/4:+.6f} meV/Ni  (ref U_Ni=6.61: -0.191670; noetron 6J: +2.07)')
    print('   Ni A  :', ' '.join(f'{x:+.3f}' for x in ma), '| Ni cfg03:', ' '.join(f'{x:+.3f}' for x in mb))
    print(f'   Ti/O A: {ta:+.4f}/{oa:+.4f} | cfg03: {tb:+.4f}/{ob:+.4f}')
