import numpy as np, itertools
exec(open('geom_nto.py').read().split('print(len')[0])
shells=[2.941,4.116,5.028,5.430,5.825,5.835]
def lab(cart):
    L=int(np.round(cart[2]/(c/3))); s=1 if cart[2]-L*c/3>0 else -1
    return L,s
cfgs={'FM':lambda L,s:1,'A':lambda L,s:(-1)**L,'cfg03':lambda L,s:s,'cfg04':lambda L,s:s*(-1)**L}
res={}
for name,f in cfgs.items():
    coef=np.zeros(6)
    for p in Ni:
        pc=p@A; Lp,sp=lab(pc)
        for q in Ni:
            for n in itertools.product((-2,-1,0,1,2),repeat=3):
                qc=(q+np.array(n))@A; d=np.linalg.norm(qc-pc)
                for k,r in enumerate(shells):
                    if abs(d-r)<0.003:
                        Lq,sq=lab(qc); coef[k]+=0.5*f(Lp,sp)*f(Lq,sq)
    res[name]=coef/len(Ni)
for k,v in res.items(): print(k,np.round(v,3))
for k in ('FM','cfg03','cfg04'): print(k,'-A',np.round(res[k]-res['A'],3),' [J1..J6], S^2=1 units')
