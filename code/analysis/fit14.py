import numpy as np, re, itertools, glob
RY=13605.693122994
def parse(f):
    t=open(f).read()
    C=np.array([[float(x) for x in l.split()] for l in t.split('CELL_PARAMETERS angstrom\n')[1].splitlines()[:3]])
    P=t.split('ATOMIC_POSITIONS crystal\n')[1].split('K_POINTS')[0].splitlines()
    sp=[l.split()[0] for l in P if l.strip()]; X=np.array([[float(v) for v in l.split()[1:4]] for l in P if l.strip()])
    return C,sp,X
def energy(f):
    e=re.findall(r'^!\s+total energy\s+=\s+(\S+)',open(f).read(),re.M); return float(e[-1]) if e else None
C,sp0,X=parse('NiTiO3_mapping_v19/cfg_03/scf.in')
ni=[i for i,s in enumerate(sp0) if s.startswith('Ni')]
# shells from geometry
d=[]
for i in ni:
  for j in ni:
    for n in itertools.product(range(-2,3),repeat=3):
      r=np.linalg.norm((X[j]+n-X[i])@C)
      if 0.1<r<6.0: d.append(r)
d=np.sort(d); sh=[]
for r in d:
  if not sh or r-sh[-1]>0.004: sh.append(r)
print('shells',np.round(sh,3))
shells=sh[:6]
rows=[];E=[];names=[]
for f in sorted(glob.glob('NiTiO3_mapping_v19/cfg_*/scf.in')):
    _,sp,_=parse(f); s={i:(1 if sp[i]=='Ni1' else -1) for i in ni}
    n=np.zeros(6)
    for a in ni:
      for b in ni:
        for nn in itertools.product(range(-2,3),repeat=3):
          r=np.linalg.norm((X[b]+nn-X[a])@C)
          for k,R in enumerate(shells):
            if abs(r-R)<0.003: n[k]+=0.5*s[a]*s[b]
    rows.append(n); E.append(energy(f.replace('scf.in','scf.out'))*RY); names.append(f.split('/')[1])
M=np.array(rows); E=np.array(E)
print('bond-sum matrix (per cell, 8 Ni):'); [print(nm,M[i]) for i,nm in enumerate(names)]
A=np.hstack([np.ones((len(E),1)),M]); print('rank',np.linalg.matrix_rank(A),'of',A.shape)
sol,res,rk,sv=np.linalg.lstsq(A,E,rcond=None); r=E-A@sol
dof=len(E)-A.shape[1]; s2=(r@r)/dof if dof>0 else np.nan
cov=s2*np.linalg.inv(A.T@A) if rk==A.shape[1] else None
print('J (meV, per bond, S=1 absorbed):',np.round(sol[1:],3))
if cov is not None: print('sigma',np.round(np.sqrt(np.diag(cov))[1:],3))
print('rms resid meV/cell',np.sqrt(np.mean(r**2)),'per Ni',np.sqrt(np.mean(r**2))/8)
np.save('M.npy',M); np.save('E.npy',E)
