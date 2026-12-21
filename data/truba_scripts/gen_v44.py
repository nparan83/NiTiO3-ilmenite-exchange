import pathlib, hashlib, shutil
exec(open('gen_rev.py').read().split('# 1) validation')[0])   # R and mk() from gen_rev.py
t = mk('NiTiO3_v0_exchange_v28/v0_u661_cfg02', 'v0_ti4_cfg02', 6.61, ['U Ti-3d 4.0'])
assert (R/'NiTiO3_k2_v29/v0_ti4_cfg02/scf.in').read_text() == t, 'generator check failed'
d = R/'NiTiO3_rev_v44'; d.mkdir(exist_ok=False); (d/'logs').mkdir()
shutil.copy(R/'NiTiO3_k2_v29/cleanup_finished_wfc.py', d)
cases = [(f'r_n5ti33_{c}', mk(f'NiTiO3_v0_exchange_v28/v0_u661_{c}', f'r_n5ti33_{c}', 5.0, ['U Ti-3d 3.3']))
         for c in ('cfg01', 'cfg02', 'cfg03', 'cfg04')]
for n, s in cases: (d/n).mkdir(); (d/n/'scf.in').write_text(s)
(d/'cases.tsv').write_text(''.join(n + '\n' for n, _ in cases))
(d/'inputs.sha256').write_text(''.join(f'{hashlib.sha256(s.encode()).hexdigest()}  {n}/scf.in\n' for n, s in cases))
print('v44 OK:', ' '.join(n for n, _ in cases)); print((d/'r_n5ti33_cfg03/scf.in').read_text().split('HUBBARD')[1])
