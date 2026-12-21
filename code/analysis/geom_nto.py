import numpy as np, itertools
a,c=5.02762,13.76711
A=np.array([[a,0,0],[-a/2,a*np.sqrt(3)/2,0],[0,0,c]])
ops=[lambda x,y,z:(x,y,z),lambda x,y,z:(-y,x-y,z),lambda x,y,z:(-x+y,-x,z)]
cent=[(0,0,0),(2/3,1/3,1/3),(1/3,2/3,2/3)]
def orbit(p):
    out=[]
    for op in ops:
        for s in (1,-1):
            q=np.array(op(*[s*v for v in p]))
            for t in cent:
                r=(q+t)%1.0
                if not any(np.allclose(r,o,atol=1e-4) or np.allclose(np.abs(r-o)%1,[0,0,0],atol=1e-4) for o in out): out.append(r)
    return np.array(out)
Ni=orbit((0,0,0.35051)); Ti=orbit((0,0,0.14422)); O=orbit((0.35198,0.03455,0.08662))
print(len(Ni),len(Ti),len(O))
def dists(P,Q,rmax):
    d=[]
    for p in P:
        for q in Q:
            for n in itertools.product(range(-2,3),repeat=3):
                v=(q+np.array(n)-p)@A; r=np.linalg.norm(v)
                if 1e-3<r<rmax: d.append(round(r,3))
    return sorted(set(d)), d
u,d=dists(Ni[:1],Ni,6.2); print('Ni-Ni',[(x,d.count(x)) for x in u])
u,d=dists(Ni[:1],O,2.3); print('Ni-O',[(x,d.count(x)) for x in u])
u,d=dists(Ti[:1],O,2.3); print('Ti-O',[(x,d.count(x)) for x in u])
np.save('ni.npy',Ni); np.save('ti.npy',Ti); np.save('o.npy',O)
