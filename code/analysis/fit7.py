import numpy as np, itertools, glob, re
src=open('fit14.py').read().split("rows=[];E=[];names=[]")[0].replace("if 0.1<r<6.0","if 0.1<r<7.2")
exec(src)
E15={'cfg_01':-3957.33031063,'cfg_02':-3957.33197270,'cfg_05':-3957.33098256,'cfg_09':-3957.33086844}
pats={'cfg_01':'++++++++','cfg_02':'+--+-++-','cfg_05':'+--++--+','cfg_09':'+++++++-'}
def counts(sp,shells):
    s={i:(1 if sp[i]=='Ni1' else -1) for i in ni}; n=np.zeros(len(shells))
    for a in ni:
      for b in ni:
        for nn in itertools.product(range(-2,3),repeat=3):
          r=np.linalg.norm((X[b]+nn-X[a])@C)
          for k,R in enumerate(shells):
            if abs(r-R)<0.003: n[k]+=0.5*s[a]*s[b]
    return n
print('shells',np.round(sh,3))
for K in (6,7,8):
  shl=sh[:K]; rows=[];E=[];nm=[]
  for c,e in E15.items():
    _,sp,_=parse(f'NiTiO3_mapping_v15/mesh_{c}/scf.in'); sp=list(sp)
    for i,ch in zip(ni,pats[c]): sp[i]='Ni1' if ch=='+' else 'Ni2'
    rows.append(counts(sp,shl)); E.append(e*RY); nm.append(c)
  for f in sorted(glob.glob('NiTiO3_mapping_v19/cfg_*/scf.in')):
    _,sp,_=parse(f); rows.append(counts(sp,shl)); E.append(energy(f.replace('scf.in','scf.out'))*RY); nm.append(f.split('/')[1])
  M=np.array(rows);E=np.array(E);A=np.hstack([np.ones((18,1)),M])
  rk=np.linalg.matrix_rank(A); s=np.linalg.lstsq(A,E,rcond=None)[0]; r=E-A@s
  dof=18-rk; sig=np.sqrt(np.diag((r@r/dof)*np.linalg.pinv(A.T@A))) if dof>0 else None
  print(f'K={K} rank={rk}/{A.shape[1]} RMS/Ni={np.sqrt(np.mean(r**2))/8:.4f}')
  print('  J',np.round(s[1:],3)); print('  sig',np.round(sig[1:],3) if sig is not None else '-')
  o=np.argsort([int(x[4:]) for x in nm]); print('  resid/Ni',dict(zip([nm[i][4:] for i in o],np.round(r[o]/8,3))))
  if K==7: print('  col7 per Ni',dict(zip([nm[i][4:] for i in o],M[o,6]/8)))
