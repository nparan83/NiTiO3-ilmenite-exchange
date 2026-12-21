import re, pathlib, hashlib, shutil, sys
R = pathlib.Path('/arf/scratch/nparan/NiTiO3')
def mk(src, prefix, uni=None, extra=(), hse=None):
    t = (R/src/'scf.in').read_text()
    t = re.sub(r"prefix = '[^']*'", f"prefix = '{prefix}'", t)
    if uni is not None:
        t = re.sub(r'(U Ni[12]-3d) \S+', lambda m: f'{m.group(1)} {uni}', t)
        if extra: t = t.rstrip('\n') + '\n' + '\n'.join(extra) + '\n'
    if hse:
        t = re.sub(r'nqx1 = \d+, nqx2 = \d+, nqx3 = \d+', 'nqx1 = 1, nqx2 = 1, nqx3 = 1', t)
        t = re.sub(r'ecutfock = \S+', f'ecutfock = {hse}', t)
    return t
# 1) validation: rebuild three existing inputs from v28 and compare byte by byte
chk = [('NiTiO3_k2_v29/v0_ti4_cfg02', mk('NiTiO3_v0_exchange_v28/v0_u661_cfg02', 'v0_ti4_cfg02', 6.61, ['U Ti-3d 4.0'])),
       ('NiTiO3_k2_v29/v0_op6_cfg02', mk('NiTiO3_v0_exchange_v28/v0_u661_cfg02', 'v0_op6_cfg02', 6.61, ['U O-2p 6.0'])),
       ('NiTiO3_k2_v30/v0_ti4_cfg04', mk('NiTiO3_v0_exchange_v28/v0_u661_cfg04', 'v0_ti4_cfg04', 6.61, ['U Ti-3d 4.0']))]
for p, t in chk:
    ok = (R/p/'scf.in').read_text() == t; print('VALIDATION', p, 'OK' if ok else 'DIFFERENT')
    if not ok: sys.exit('Generator does not reproduce the existing input; stopping.')
P = lambda c: f'NiTiO3_v0_exchange_v28/v0_u661_{c}'
NCs = {'cfg01': 'NiTiO3_nc4_v34', 'cfg02': 'NiTiO3_hse_v31', 'cfg03': 'NiTiO3_hse_v31', 'cfg04': 'NiTiO3_nc4_v34'}
HSs = {'cfg01': 'NiTiO3_hse_v38', 'cfg02': 'NiTiO3_hse_v37', 'cfg03': 'NiTiO3_hse_v38', 'cfg04': 'NiTiO3_hse_v38'}
C4 = ('cfg01', 'cfg02', 'cfg03', 'cfg04')
runs = {'NiTiO3_rev_v41': [(f'r_ti2_{c}', mk(P(c), f'r_ti2_{c}', 6.61, ['U Ti-3d 2.0'])) for c in C4]
          + [(f'r_n5ti4_{c}', mk(P(c), f'r_n5ti4_{c}', 5.0, ['U Ti-3d 4.0'])) for c in C4]
          + [(f'r_ti6_{c}', mk(P(c), f'r_ti6_{c}', 6.61, ['U Ti-3d 6.0'])) for c in ('cfg01', 'cfg04')]
          + [(f'r_op6_{c}', mk(P(c), f'r_op6_{c}', 6.61, ['U O-2p 6.0'])) for c in ('cfg01', 'cfg04')]
          + [(f'r_ti001_{c}', mk(P(c), f'r_ti001_{c}', 6.61, ['U Ti-3d 0.01'])) for c in ('cfg02', 'cfg03')],
        'NiTiO3_rev_v42': [(f'nc_u5_{c}', mk(f'{NCs[c]}/nc_u661_{c}', f'nc_u5_{c}', 5.0)) for c in C4],
        'NiTiO3_rev_v43': [(f'hq1_f{f}_{c}', mk(f'{HSs[c]}/nc_hse_{c}', f'hq1_f{f}_{c}', hse=f'{f}.0')) for f in (200, 400) for c in C4]}
for run, cases in runs.items():
    d = R/run; d.mkdir(exist_ok=False); (d/'logs').mkdir()
    shutil.copy(R/'NiTiO3_k2_v29/cleanup_finished_wfc.py', d)
    for n, t in cases: (d/n).mkdir(); (d/n/'scf.in').write_text(t)
    (d/'cases.tsv').write_text(''.join(n + '\n' for n, _ in cases))
    (d/'inputs.sha256').write_text(''.join(f'{hashlib.sha256(t.encode()).hexdigest()}  {n}/scf.in\n' for n, t in cases))
    print(run, len(cases), 'cases:', ' '.join(n for n, _ in cases))
