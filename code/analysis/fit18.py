import numpy as np, itertools, glob
exec(open('fit14.py').read().split("rows=[];E=[];names=[]")[0].replace("print('shells',np.round(sh,3))",""))
E15={'cfg_01':-3957.33031063,'cfg_02':-3957.33197270,'cfg_05':-3957.33098256,'cfg_09':-3957.33086844}  # v15r/mesh (5x3x5), user TRUBA output 29.11
def counts(sp):
    s={i:(1 if sp[i]=='Ni1' else -1) for i in ni}; n=np.zeros(6)
    for a in ni:
      for b in ni:
        for nn in itertools.product(range(-2,3),repeat=3):
          r=np.linalg.norm((X[b]+nn-X[a])@C)
          for k,R in enumerate(shells):
            if abs(r-R)<0.003: n[k]+=0.5*s[a]*s[b]
    return n
rows,E,names,role=[],[],[],[]
for c,e in E15.items():
    _,sp,X2=parse(f'NiTiO3_mapping_v15/mesh_{c}/scf.in'); assert np.allclose(X2,X,atol=1e-6)
    pat={'cfg_01':'++++++++','cfg_02':'+--+-++-','cfg_05':'+--++--+','cfg_09':'+++++++-'}[c]  # build_map15.py
    sp=list(sp)
    for i,ch in zip(ni,pat): sp[i]='Ni1' if ch=='+' else 'Ni2'
    rows.append(counts(sp)); E.append(e*RY); names.append(c); role.append('fit')
    print(c,''.join('+' if sp[i]=='Ni1' else '-' for i in ni), rows[-1])
import csv
ho={l.split()[0]:l.split()[1] for l in open('NiTiO3_mapping_v19/map19_cases.tsv')}
for f in sorted(glob.glob('NiTiO3_mapping_v19/cfg_*/scf.in')):
    _,sp,_=parse(f); nm=f.split('/')[1]; rows.append(counts(sp)); E.append(energy(f.replace('scf.in','scf.out'))*RY); names.append(nm); role.append(ho[nm])
M=np.array(rows);E=np.array(E);A=np.hstack([np.ones((len(E),1)),M])
def fit(idx,fixJ1=None):
    if fixJ1 is None:
        s=np.linalg.lstsq(A[idx],E[idx],rcond=None)[0]; return s
    B=np.delete(A,1,axis=1); s=np.linalg.lstsq(B[idx],E[idx]-fixJ1*M[idx,0],rcond=None)[0]; return np.insert(s,1,fixJ1)
def report(lbl,idx):
    s=fit(idx); r=E[idx]-A[idx]@s; dof=len(idx)-7; s2=r@r/dof
    sig=np.sqrt(np.diag(s2*np.linalg.inv(A[idx].T@A[idx])))
    sf=fit(idx,-0.12); rf=E[idx]-A[idx]@sf
    print(f'{lbl}: n={len(idx)} rank={np.linalg.matrix_rank(A[idx])}')
    print('  J  ',np.round(s[1:],3)); print('  sig',np.round(sig[1:],3))
    print('  RMS meV/cell',round(np.sqrt(np.mean(r**2)),4),' J1=-0.12 RMS',round(np.sqrt(np.mean(rf**2)),4),' ratio',round(np.sqrt(np.mean(rf**2))/np.sqrt(np.mean(r**2)),2))
    return s
allidx=list(range(len(E))); fitidx=[i for i in allidx if role[i]=='fit']; hoidx=[i for i in allidx if role[i]!='fit']
s14=report('fit set (14)',fitidx)
print('  held-out resid meV/cell',np.round(E[hoidx]-A[hoidx]@s14,3), ' per Ni',np.round((E[hoidx]-A[hoidx]@s14)/8,3))
s18=report('all 18',allidx)
print('E-Emin per Ni (meV):',dict(zip(names,np.round((E-E.min())/8,3))))
np.savez('fit18.npz',M=M,E=E,names=names,role=role)
