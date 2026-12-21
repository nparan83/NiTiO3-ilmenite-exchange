
"""LSWT for ilmenite NiTiO3, six/seven-shell Heisenberg + easy-plane D, A-type order k=(0,0,3/2).
H = sum_bonds J S_i.S_j (each bond once, J>0 AFM) + D sum_i (S_i^z)^2 ; S = 1.
Structure: Dey et al., PRB 103, 134438 (2021), 100 K. Colpa diagonalisation."""
import numpy as np, itertools
from scipy.linalg import cholesky, eigh
a, c, zNi = 5.02762, 13.76711, 0.35051
S = 1.0
Ah = np.array([[a,0,0],[-a/2,a*np.sqrt(3)/2,0],[0,0,c]])
Bh = 2*np.pi*np.linalg.inv(Ah).T
cent = [np.array(v) for v in [(0,0,0),(2/3,1/3,1/3),(1/3,2/3,2/3)]]
ni_frac = [(b+t)%1.0 for b in [np.array([0,0,zNi]),np.array([0,0,-zNi])] for t in cent]
Mlat = np.array([[1,0,0],[0,1,0],[4/3,2/3,2/3]])@Ah
Minv = np.linalg.inv(Mlat)
pos = np.array([(f+np.array(n))@Ah for f in ni_frac for n in itertools.product(range(-3,4),range(-3,4),range(-2,3))])
layer = lambda r: int(np.round(3*r[2]/c))
def _red(r):
    f = r@Minv; return f-np.floor(f+1e-9)
sites = []
for r in pos:
    f = _red(r)
    if not any(np.allclose(f,s,atol=1e-6) for s in sites): sites.append(f)
sites = np.array(sites); site_cart = sites@Mlat; n = len(sites)
def sub_index(r):
    f = _red(r)
    for i,s in enumerate(sites):
        d = f-s; d -= np.round(d)
        if np.allclose(d,0,atol=1e-6): return i
    raise ValueError
sgn = np.array([(-1)**layer(r) for r in site_cart])
SHELLS = {'J1':2.941,'J2':4.116,'J3':5.028,'J4':5.430,'J5':5.825,'J6':5.835,'J7':6.498}
bonds = []
for i,ri in enumerate(site_cart):
    d = pos-ri; dist = np.linalg.norm(d,axis=1)
    for k in np.where((dist>0.1)&(dist<6.6))[0]:
        nm = [s for s,v in SHELLS.items() if abs(dist[k]-v)<0.004]
        if nm: bonds.append((i,sub_index(pos[k]),d[k],nm[0]))
xh,yh,zh = np.eye(3)
U = [sgn[i]*xh for i in range(n)]
V = [(yh+1j*zh) if sgn[i]>0 else (yh-1j*zh) for i in range(n)]
def hkl(h,k,l): return np.array([h,k,l])@Bh
def Hk(k,J,D):
    A = np.zeros((n,n),complex); B = np.zeros((n,n),complex)
    for (i,j,dl,s) in bonds:
        Jv = J.get(s,0.0)
        if Jv == 0: continue
        w = 0.5*Jv; cc = U[i]@U[j]; ph = np.exp(1j*k@dl)
        A[i,i] += -w*S*cc; A[j,j] += -w*S*cc
        A[i,j] += w*S/2*(V[i]@V[j].conj())*ph; A[j,i] += w*S/2*(V[j]@V[i].conj())/ph
        B[i,j] += w*S/2*(V[i]@V[j])*ph;        B[j,i] += w*S/2*(V[i]@V[j])/ph
    for i in range(n):
        vz = V[i][2]; A[i,i] += D*S*abs(vz)**2; B[i,i] += D*S*vz**2
    return A,B
G = np.diag([1.]*n+[-1.]*n)
def bigM(k,J,D):
    A,B = Hk(k,J,D); Am,_ = Hk(-k,J,D)
    return np.block([[A,B],[B.conj().T,Am.T]])
def omega(k,J,D):
    ev = np.linalg.eigvals(G@bigM(k,J,D))
    return np.sort(ev.real)[n:], np.max(np.abs(ev.imag))
def colpa(k,J,D,shift=1e-7):
    M = bigM(k,J,D); M = (M+M.conj().T)/2+shift*np.eye(2*n)
    K = cholesky(M)
    L,Uv = eigh(K@G@K.conj().T)
    idx = np.argsort(L)[::-1]; L = L[idx]; Uv = Uv[:,idx]
    E = G@np.diag(L)
    T = np.linalg.inv(K)@Uv@np.diag(np.sqrt(np.abs(np.diag(E))))
    return np.diag(E).real, T   # 2n entries: [particle energies..., energies of the b^dagger columns...]
def sqw_modes(Qc,J,D):
    """mode energies and unpolarised neutron weights (perp. projector), no form factor"""
    e,T = colpa(Qc,J,D); w = e[n:]   # energy belonging to each b^dagger column (fixes ordering)
    ph = np.ones(n)   # Fourier convention a_i ~ e^{ik r_i} with full positions: basis phase already inside a_k
    amp = np.zeros((3,n),complex)
    for mu in range(3):
        W = np.concatenate([ph*np.array([V[a_][mu].conj() for a_ in range(n)]),
                            ph*np.array([V[a_][mu] for a_ in range(n)])])*np.sqrt(S/2)
        amp[mu] = (W@T)[n:]
    q = Qc/np.linalg.norm(Qc); P = np.eye(3)-np.outer(q,q)
    return w, np.real(np.einsum('im,ij,jm->m',amp,P,amp.conj()))
def combos(J):
    j15 = J['J1']+J['J5']; e1 = -3*j15+6*J['J4']; e2 = -3*j15+J['J2']+3*J['J6']
    return dict(J15=j15,N1A=e1,N2A=e2,Lam=J['J2']+6*J['J4']+3*J['J6'])
def path(pts,m=60):
    out = []
    for p,q in zip(pts[:-1],pts[1:]):
        for t in np.linspace(0,1,m,endpoint=False): out.append((1-t)*np.array(p)+t*np.array(q))
    out.append(np.array(pts[-1])); return np.array(out)
JINS = dict(J1=-0.12,J2=0.24,J3=-0.08,J4=0.25,J5=-0.07,J6=0.23)   # Rathnayaka PRB 112, 104426 (2025)
def mirror(J, split='scale'):
    """swap E_N1-E_A and E_N2-E_A at fixed J1,J3,J5 (hence fixed J1+J5 and Lambda)"""
    cb = combos(J); m = dict(J)
    m['J4'] = (cb['N2A']+3*cb['J15'])/6; T = cb['N1A']+3*cb['J15']; T0 = J['J2']+3*J['J6']
    if split=='scale': m['J2'] = J['J2']*T/T0; m['J6'] = J['J6']*T/T0
    elif split=='J6':  m['J6'] = (T-J['J2'])/3
    elif split=='J2':  m['J2'] = T-3*J['J6']
    return m
