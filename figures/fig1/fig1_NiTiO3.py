# Colab: once drive.mount("/content/drive") calistirin; dosyalar Research/DFT/NiTiO3 altina kaydedilir
# Figure 1 (v2, 06.12.2026) — ilmenite NiTiO3: structure, exchange paths, four collinear configurations
# Structure: Dey et al., PRB 103, 134438 (2021), 100 K single-crystal XRD, R-3 (hexagonal setting)
# v2 changes: (c) neighbours drawn filled/open by buckling sublattice (same as centre = filled, opposite = open);
#             (d) "A (ground state)" -> "A (experimental order)"; (a) arrows unchanged (layers at z~0 and z~c are
#             separated by c and antiparallel because the magnetic cell is doubled) -> stated in the caption.
import os, numpy as np, itertools, matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, FancyArrowPatch
from matplotlib.lines import Line2D
from scipy.spatial import ConvexHull

a, c = 5.02762, 13.76711
A = np.array([[a, 0, 0], [-a/2, a*np.sqrt(3)/2, 0], [0, 0, c]])
ops = [lambda x, y, z: (x, y, z), lambda x, y, z: (-y, x-y, z), lambda x, y, z: (-x+y, -x, z)]
cent = [(0, 0, 0), (2/3, 1/3, 1/3), (1/3, 2/3, 2/3)]
def orbit(p):
    out = []
    for op in ops:
        for s in (1, -1):
            q = np.array(op(*[s*v for v in p]))
            for t in cent:
                r = (q + t) % 1.0
                if not any(np.allclose((r-o+0.5) % 1-0.5, 0, atol=1e-4) for o in out): out.append(r)
    return np.array(out)
NI, TI, OX = orbit((0, 0, 0.35051)), orbit((0, 0, 0.14422)), orbit((0.35198, 0.03455, 0.08662))
def images(F, rng):
    return np.array([(f+np.array(n))@A for f in F for n in itertools.product(*rng)])
SH = {'J1': 2.941, 'J2': 4.116, 'J3': 5.028, 'J4': 5.430, 'J5': 5.825, 'J6': 5.835}
COL = {'J1': '#000000', 'J3': '#8c8c8c', 'J5': '#ff7f0e', 'J2': '#9467bd', 'J4': '#8c564b', 'J6': '#e377c2'}
CNI, CTI, CO = '#3a9d3a', '#4C72B0', '#d62728'
def upper(p):            # buckling sublattice: Ni above (True) or below (False) the mid-plane of its layer
    return p[2] - np.round(p[2]/(c/3))*(c/3) > 0

def rot(el, az):
    e, z = np.radians(el), np.radians(az)
    Rz = np.array([[np.cos(z), -np.sin(z), 0], [np.sin(z), np.cos(z), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]])
    return Rx @ Rz
def proj(P, R):
    Q = P @ R.T
    return Q[:, [0, 2]], Q[:, 1]

fig = plt.figure(figsize=(7.2, 7.6))
# ---------------- (a) magnetic cell rendered in VESTA (fig1a_vesta.png, a x b x 2c) ----------------
axa = fig.add_axes([0.0, 0.30, 0.40, 0.70]); axa.axis('off')
_img = plt.imread(os.environ.get('FIG1A_PNG', 'fig1a_vesta.png'))
axa.imshow(_img, interpolation='lanczos'); axa.set_aspect('equal')
_h, _w = _img.shape[:2]; axa.set_xlim(-0.95*_w, 1.02*_w); axa.set_ylim(_h*1.01, -0.01*_h)
_ox, _oy, _L = -0.80*_w, 0.60*_h, 0.30*_w      # compass: c up, a right (b points into the page)
axa.annotate('', xy=(_ox, _oy-_L), xytext=(_ox, _oy), arrowprops=dict(arrowstyle='-|>', lw=1.4, color='k'))
axa.annotate('', xy=(_ox+_L, _oy), xytext=(_ox, _oy), arrowprops=dict(arrowstyle='-|>', lw=1.4, color='k'))
axa.text(_ox, _oy-_L*1.12, r'$c$', ha='center', va='bottom', fontsize=12)
axa.text(_ox+_L*1.1, _oy, r'$a$', ha='left', va='center', fontsize=12)
axa.legend(handles=[Line2D([], [], marker='s', ls='', mfc=CNI, mec='k', alpha=0.6, ms=10, label=r'NiO$_6$'),
                    Line2D([], [], marker='s', ls='', mfc=CTI, mec='k', alpha=0.6, ms=10, label=r'TiO$_6$'),
                    Line2D([], [], marker='o', ls='', mfc=CO, mec='k', ms=6, label='O'),
                    Line2D([], [], color='#008080', lw=1.6, marker='>', ms=5, label=r'Ni moment $+a$'),
                    Line2D([], [], color='k', lw=1.6, marker='<', ms=5, label=r'Ni moment $-a$')],
           loc='lower left', bbox_to_anchor=(0.0, 0.03), fontsize=10, frameon=False, handletextpad=0.3, borderaxespad=0)
axa.text(0.02, 0.99, '(a)', transform=axa.transAxes, fontsize=10, fontweight='bold', va='top')

# ---------------- (b) in-plane paths (top view of one Ni honeycomb layer) ----------------
axb = fig.add_axes([0.41, 0.63, 0.40, 0.36]); axb.set_aspect('equal'); axb.axis('off')
P = images(NI, [range(-3, 4), range(-3, 4), (-1, 0, 1)])
lay = P[np.abs(P[:, 2]) < 0.1*c]
ctr = lay[np.argmin(np.linalg.norm(lay[:, :2], axis=1) + 10*(lay[:, 2] < 0))]
win = lay[np.linalg.norm(lay[:, :2]-ctr[:2], axis=1) < 7.6]
for k in ('J5', 'J3', 'J1'):
    for q in win:
        if abs(np.linalg.norm(q-ctr)-SH[k]) < 0.004:
            axb.plot([ctr[0], q[0]], [ctr[1], q[1]], color=COL[k], lw=1.8 if k == 'J1' else 1.3, ls='--' if k == 'J3' else '-', zorder=2)
for q in win:
    for r in win:
        if 1 < np.linalg.norm(q-r) < SH['J1']+0.004:
            axb.plot([q[0], r[0]], [q[1], r[1]], color='0.8', lw=0.6, zorder=1)
for q in win:
    up = q[2] > 0
    axb.add_patch(Circle(q[:2], 0.33, fc=CNI if up else 'white', ec=CNI if not up else 'k', lw=1.0, zorder=3))
axb.add_patch(Circle(ctr[:2], 0.42, fc=CNI, ec='k', lw=1.4, zorder=4))
axb.set_xlim(ctr[0]-7.0, ctr[0]+7.0); axb.set_ylim(ctr[1]-6.4, ctr[1]+7.4)
hb = [Line2D([], [], color=COL[k], lw=1.6, ls='--' if k == 'J3' else '-', label=fr'$J_{k[1]}$ {SH[k]:.3f} Å, $z$={z}') for k, z in (('J1', 3), ('J3', 6), ('J5', 3))]
hb += [Line2D([], [], marker='o', ls='', mfc=CNI, mec='k', ms=6, label='Ni (upper)'),
       Line2D([], [], marker='o', ls='', mfc='white', mec=CNI, ms=6, label='Ni (lower)')]
axb.legend(handles=hb, loc='center left', bbox_to_anchor=(0.98, 0.5), fontsize=9, frameon=False, handlelength=1.6)
axb.text(0.0, 1.0, r'$\bf{(b)}$  in-plane paths, view along $c$', transform=axb.transAxes, fontsize=9, va='top')

# ---------------- (c) inter-layer paths (side view); filled = same sublattice as centre, open = opposite ----------------
axc = fig.add_axes([0.41, 0.30, 0.40, 0.32]); axc.set_aspect('equal'); axc.axis('off')
Rc = rot(4, -100)
P3 = images(NI, [range(-3, 4), range(-3, 4), (-1, 0, 1)])
c0 = P3[np.argmin(np.linalg.norm(P3 - np.array([0, 0, NI[0][2]*c]), axis=1))]
near = P3[(np.linalg.norm(P3-c0, axis=1) < 6.0) & (np.linalg.norm(P3-c0, axis=1) > 0.1)]
near = near[np.abs(near[:, 2]-c0[2]) > 2.0]
xy0, _ = proj(c0[None, :], Rc)
for k in ('J4', 'J6', 'J2'):
    for q in near:
        if abs(np.linalg.norm(q-c0)-SH[k]) < 0.004:
            xy, _ = proj(q[None, :], Rc)
            same = upper(q) == upper(c0)
            axc.plot([xy0[0, 0], xy[0, 0]], [xy0[0, 1], xy[0, 1]], color=COL[k], lw=1.8 if k == 'J2' else 1.2, zorder=2)
            axc.add_patch(Circle(xy[0], 0.30, fc=CNI if same else 'white', ec='k' if same else CNI, lw=0.9, zorder=3))
axc.add_patch(Circle(xy0[0], 0.40, fc=CNI, ec='k', lw=1.4, zorder=4))
for L in (-1, 0, 1):
    zl = (np.round(c0[2]/(c/3))+L)*c/3
    pz = proj(np.array([[c0[0], c0[1], zl]]), Rc)[0][0, 1]
    axc.axhline(pz, color='0.85', lw=0.6, zorder=0)
axc.set_xlim(xy0[0, 0]-6.0, xy0[0, 0]+6.0); axc.set_ylim(xy0[0, 1]-5.9, xy0[0, 1]+6.6)
hc = [Line2D([], [], color=COL[k], lw=1.6, label=fr'$J_{k[1]}$ {SH[k]:.3f} Å, $z$={z}') for k, z in (('J2', 1), ('J4', 6), ('J6', 3))]
hc += [Line2D([], [], marker='o', ls='', mfc=CNI, mec='k', ms=6, label='same sublattice'),
       Line2D([], [], marker='o', ls='', mfc='white', mec=CNI, ms=6, label='opposite sublattice')]
axc.legend(handles=hc, loc='center left', bbox_to_anchor=(0.98, 0.5), fontsize=9, frameon=False, handlelength=1.6)
axc.text(0.0, 1.0, r'$\bf{(c)}$  inter-layer paths, view $\perp c$', transform=axc.transAxes, fontsize=9, va='top')

# ---------------- (d) four collinear configurations ----------------
cfg = [('FM', lambda L, s: 1, r'$J_2+6J_4+3J_6$'),
       ('A (experimental order)', lambda L, s: (-1)**L, r'0 (reference)'),
       ('N1', lambda L, s: s, r'$-3(J_1+J_5)+6J_4$'),
       ('N2', lambda L, s: s*(-1)**L, r'$-3(J_1+J_5)+J_2+3J_6$')]
for i, (nm, f, txt) in enumerate(cfg):
    ax = fig.add_axes([0.02+0.245*i, 0.02, 0.23, 0.25]); ax.set_xlim(-1.6, 1.6); ax.set_ylim(-0.9, 4.1); ax.axis('off')
    for L in range(4):
        y = L*1.0
        ax.plot([-1.3, 1.3], [y, y], color='0.85', lw=0.6, zorder=0)
        for s, x in ((1, 0.55), (-1, -0.55)):
            yy = y + 0.12*s
            ax.add_patch(Circle((x, yy), 0.14, fc=CNI if s > 0 else 'white', ec='k' if s > 0 else CNI, lw=0.9, zorder=3))
            sp = f(L, s)
            ax.add_patch(FancyArrowPatch((x-0.38*sp, yy), (x+0.38*sp, yy), arrowstyle='-|>', mutation_scale=7, lw=1.0, color='k', zorder=4))
        if L < 3: ax.plot([0.55, -0.55], [y+0.12, y+1-0.12], color=COL['J2'], lw=1.0, ls=':', zorder=1)
    ax.text(0, 3.65, nm, ha='center', fontsize=9, fontweight='bold')
    ax.text(0, -0.65, txt, ha='center', fontsize=9)
fig.text(0.01, 0.285, '(d)', fontsize=10, fontweight='bold')
fig.text(0.06, 0.285, r'collinear states of the four-state mapping; Ni layers stacked along $c$, dotted: $J_2$ pair; below: $E-E_{\rm A}$ per Ni ($S$ = 1)', fontsize=8.6)
import os
out = '/content/drive/MyDrive/Research/DFT/NiTiO3/' if os.path.isdir('/content/drive/MyDrive') else os.environ.get('FIG1_OUT', '')
fig.savefig(f'{out}fig1_NiTiO3.png', dpi=400)
plt.show()
print('ok')
