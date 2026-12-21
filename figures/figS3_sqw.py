import os, sys, pathlib
import matplotlib; matplotlib.use('Agg')
# The original run loaded a figure-style helper (font sizes, panel letters, layout check).
# These stubs keep the data and plotting code runnable without it; styling may differ slightly.
apply_figure_style = lambda **k: None
set_frame = panel_letter = goodness_arrow = lambda *a, **k: None
panel_crops = lambda *a, **k: {}
render_check = lambda *a, **k: {}
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'code' / 'lswt'))
os.makedirs('code', exist_ok=True)

import numpy as np, sys, matplotlib.pyplot as plt
import lswt_nto as L
D=0.12; mir=L.mirror(L.JINS)
paths={'(H, 0, 1.5)':(L.path([(-1.5,0,1.5),(1.5,0,1.5)],121),0,'H (r.l.u.)'),
       '(0, 0, L)':(L.path([(0,0,0.05),(0,0,6)],150),2,'L (r.l.u.)'),
       '(1, 0, L)':(L.path([(1,0,0),(1,0,6)],150),2,'L (r.l.u.)')}
ew=np.linspace(0,4.5,226); sig=0.25/2.355
def smap(P,J):
    out=np.zeros((len(P),len(ew)))
    for i,h in enumerate(P):
        w,I=L.sqw_modes(L.hkl(*h),J,D)
        for wm,Im in zip(w,I):
            if wm>0.02: out[i]+=Im*np.exp(-0.5*((ew-wm)/sig)**2)/(sig*np.sqrt(2*np.pi))
    return out
apply_figure_style(sizes=(9,8,7))
fig,axs=plt.subplots(2,3,figsize=(7.2,4.4),sharey=True,gridspec_kw=dict(hspace=0.35,wspace=0.12))
for j,(pn,(P,ci,lab)) in enumerate(paths.items()):
    a=smap(P,L.JINS); b=smap(P,mir); vmax=np.percentile(a,99.0)
    for i,(m,nm) in enumerate(((a,'INS fit'),(b,'mirror'))):
        ax=axs[i,j]; ax.pcolormesh(P[:,ci],ew,np.clip(m.T,0,vmax),shading='auto',cmap='viridis',vmin=0,vmax=vmax,rasterized=True)
        ax.set_ylim(0.3,4.4)
        if i==0: ax.set_title(pn,loc='left')
        if i==1: ax.set_xlabel(lab)
        if j==0: ax.set_ylabel(f'{nm}\nenergy (meV)')
for k,ax in enumerate(axs.flat): panel_letter(ax,'abcdef'[k],dx=-0.12 if k%3 else -0.30)
# Methods:
# 1. Linear spin-wave S(Q,w) for the six-shell model (each bond once, S = 1, easy-plane D = 0.12 meV, A-type order, structure of Dey et al. 2021).
# 2. Top row: INS parameters of Rathnayaka et al. (2025); bottom row: mirror model (same J1, J3, J5; J4 = 0.155 meV, J2 + 3J6 = 1.50 meV, J2 and J6 scaled together).
# 3. Unpolarised cross-section at T = 0 without magnetic form factor; each mode broadened by a Gaussian of 0.25 meV FWHM (elastic resolution of the measurement).
# 4. Colour scale common to both rows of a column, clipped at the 99th percentile of the INS map.
fig.savefig('figS3_sqw.png')
print({k:v for k,v in render_check(fig,final_width_in=7.2,min_pt=7).items() if v})
plt.close(fig)
