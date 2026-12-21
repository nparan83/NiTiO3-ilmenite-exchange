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
out = '.'

# ---- notebook cell 49: Figs 3, 4, 5 ----

import numpy as np, pandas as pd, sys, matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import lswt_nto as L
D=0.12
# four-state energies (meV/Ni) FM-A, N1-A, N2-A: unrounded where available (rev_final.txt / audit recomputation), v27 from Table 2
S={'U5':(3.666,0.194,0.576),'U661':(2.60988,-0.19167,0.14840),'Ti2':(1.85085,0.39082,0.79212),'Ti4':(1.21955,0.92733,1.41564),
   'Ti6':(0.76376,1.39088,1.99541),'O6':(0.92257,-0.22449,0.01765),'U5Ti4':(1.89034,1.65401,2.23484),'U5Ti33':(2.15164,1.41741,1.95340),
   'NCPBE':(10.04066,2.38079,1.79667),'NCU5':(3.39765,0.74277,1.09172),'NCU661':(2.43243,0.18242,0.49314),'HSEq1':(2.15967,2.05820,2.43073),
   'HSEq2':(2.11783,2.65161,2.86240),'INS':(2.43,2.07,1.50)}
gmu=2.23*0.0578838
R={k:dict(j15=(e1-e3-e4)/6,j4=(e1+e3-e4)/12,c=(e1-e3+e4)/2,B=2*e1/gmu,n1=e3,n2=e4,dE=e4-e3) for k,(e1,e3,e4) in S.items()}
for k in R: print(k,"dE=%.3f"%R[k]['dE'])
scan=pd.read_csv('nto_mirror_scan_D012.csv').sort_values('dE_N2_N1')
dfts=[k for k in R if k not in ('INS','NCPBE')]
Cpred={k:np.interp(R[k]['dE'],scan.dE_N2_N1,scan.C) for k in dfts}
print("predicted C (INS Lambda, J1+J5):",{k:round(v,2) for k,v in Cpred.items()}, "range %.2f-%.2f"%(min(Cpred.values()),max(Cpred.values())))
apply_figure_style(sizes=(9,8,7))
out='/home/claude/ms'
# ---------- Fig 3: NC chain, PBE off-scale annotated ----------
keys=['NCPBE','NCU5','NCU661','HSEq1','HSEq2']; lab=['PBE','+U\n5.0','+U\n6.61','HSE\n$q$ 1$^3$','HSE\n$q$ 2$^3$']
col=['#9e9e9e','#8DA0CB','#4C72B0','#98DF8A','#2ca02c']
fig,ax=plt.subplots(1,4,figsize=(7.2,2.7),gridspec_kw=dict(wspace=0.55))
spec=(('j15',r'$J_1+J_5$ (meV)',-0.19,None),('j4',r'$J_4$ (meV)',0.25,(0,0.34)),('c',r'$J_2+3J_6$ (meV)',0.93,(0,2.2)),('B',r'$B_{\rm sat}$ (T)',36.0,(0,62)))
for i,(a,(q,yl,ref,yr)) in enumerate(zip(ax,spec)):
    v=np.array([R[k][q] for k in keys]); vplot=v.copy()
    if yr: vplot=np.minimum(v,yr[1]*0.97)
    a.bar(range(5),vplot,color=col,width=0.65); a.axhline(ref,color='k',ls=':',lw=0.9); a.axhline(0,color='k',lw=0.5)
    if yr:
        a.set_ylim(*yr); 
        if v[0]>yr[1]: a.text(0,yr[1]*0.80,('%.0f'%v[0]) if q=='B' else ('%.2f'%v[0]),ha='center',fontsize=7,color='k',rotation=90,va='top',bbox=dict(fc='white',ec='none',pad=0.5))
    a.set_xticks(range(5)); a.set_xticklabels(lab,fontsize=7); a.set_ylabel(yl)
    panel_letter(a,'abcd'[i],dx=-0.42)
# Methods:
# 1. Norm-conserving chain: four-state energies (FM, A, N1, N2) at the experimental structure, mapped with Eqs. (6a)-(6c); B_sat from Eq. (2), g = 2.23.
# 2. HSE06 with exact-exchange q meshes 1x1x1 and 2x2x2; PBE bars that exceed the axis are cut and labelled with their value.
# 3. Dotted lines: INS-derived combinations (Rathnayaka et al. 2025) and measured B_sat 36.0 T (Dey et al. 2020).
fig.savefig(f'{out}/fig3_chain.png'); print("fig3",{k:v for k,v in render_check(fig,final_width_in=7.2,min_pt=7).items() if v}); plt.close(fig)
# ---------- Fig 4: N1/N2 map with INS and its mirror ----------
fig,ax=plt.subplots(figsize=(6.6,3.7))
pts=[('U5','PAW $U_{Ni}$ 5.0','#bdbdbd','o'),('U661','PAW $U_{Ni}$ 6.61','#636363','o'),('Ti2','6.61 + $U_{Ti}$ 2','#9ecae1','o'),('Ti4','6.61 + $U_{Ti}$ 4','#4292c6','o'),('Ti6','6.61 + $U_{Ti}$ 6','#08519c','o'),
     ('O6','6.61 + $U_{O}$ 6','#d62728','D'),('U5Ti33','5.0 + $U_{Ti}$ 3.3','#fdae6b','s'),('U5Ti4','5.0 + $U_{Ti}$ 4','#e6550d','s'),
     ('NCPBE','NC PBE','white','^'),('NCU5','NC PBE+$U$ 5.0','#c7e9c0','^'),('NCU661','NC PBE+$U$ 6.61','#74c476','^'),('HSEq1','NC HSE06, $q$ 1$^3$','#a1d99b','v'),('HSEq2','NC HSE06, $q$ 2$^3$','#238b45','v')]
for k,l,c,m in pts: ax.plot(R[k]['n1'],R[k]['n2'],m,mfc=c,mec='k',mew=0.6,ms=6.5,ls='',label=l,alpha=0.9)
ax.plot(2.07,1.50,'*',mfc='gold',mec='k',ms=14,mew=0.7,ls='',label='INS fit (Rathnayaka et al.)')
ax.plot(1.50,2.07,'*',mfc='white',mec='k',ms=13,mew=0.9,ls='',label='mirror of INS fit')
ax.plot([2.07,1.50],[1.50,2.07],color='0.5',lw=0.6,ls='--')
lim=[-0.5,3.2]; ax.plot(lim,lim,'k-',lw=0.6)
ax.set_xlim(lim); ax.set_ylim(lim); ax.set_aspect('equal')
ax.set_xlabel(r'$E_{\rm N1}-E_{\rm A}$ (meV/Ni)'); ax.set_ylabel(r'$E_{\rm N2}-E_{\rm A}$ (meV/Ni)')
ax.text(3.1,-0.35,r'$E_{\rm N2}<E_{\rm N1}$',ha='right',fontsize=8); ax.text(-0.4,3.0,r'$E_{\rm N2}>E_{\rm N1}$',ha='left',fontsize=8)
ax.legend(fontsize=7,loc='center left',bbox_to_anchor=(1.02,0.5),handletextpad=0.3,labelspacing=0.45)
# Methods:
# 1. Energies of the N1 and N2 in-plane Neel states relative to the A-type state for all DFT settings (Tables 2-3).
# 2. INS fit: six-shell parameters of Rathnayaka et al. (2025); mirror: same J1+J5 and Lambda with the two energies exchanged, which leaves the magnon energies unchanged within 0.06 meV (Sec. 3.5).
fig.savefig(f'{out}/fig4_discriminant.png'); print("fig4",{k:v for k,v in render_check(fig,final_width_in=6.6,min_pt=7).items() if v}); plt.close(fig)
# ---------- Fig 5: LSWT degeneracy and optical-intensity contrast (D = 0.12 meV) ----------
def opt_I(J,Q):
    w,I=L.sqw_modes(L.hkl(*Q),J,D); o=np.argsort(w)[2:]; return I[o].sum()
mir=L.mirror(L.JINS)
Lg=np.linspace(0,6,241)
WI=np.array([L.omega(L.hkl(1,0,l),L.JINS,D)[0] for l in Lg]); WM=np.array([L.omega(L.hkl(1,0,l),mir,D)[0] for l in Lg])
prI=np.array([opt_I(L.JINS,(1,0,l)) for l in Lg]); prM=np.array([opt_I(mir,(1,0,l)) for l in Lg])
cI=opt_I(L.JINS,(1,0,3.88))/opt_I(L.JINS,(1,0,5.35)); cM=opt_I(mir,(1,0,3.88))/opt_I(mir,(1,0,5.35))
CI,CM,CD='#222222','#d95f02','#7570b3'
fig,axs=plt.subplots(1,3,figsize=(7.2,2.6),gridspec_kw=dict(width_ratios=[1,1,1.15],wspace=0.42))
ax=axs[0]
for b in range(4):
    ax.plot(Lg,WI[:,b],color=CI,lw=1.4,label='INS fit' if b==0 else None); ax.plot(Lg,WM[:,b],color=CM,lw=1.0,ls='--',label='mirror' if b==0 else None)
ax.set_xlabel('L in (1, 0, L) (r.l.u.)'); ax.set_ylabel('magnon energy (meV)'); ax.set_xlim(0,6); ax.set_ylim(0,4.2)
ax.set_title('Same energies',loc='left'); ax.legend(loc='center',fontsize=7,handlelength=1.8,ncol=2,columnspacing=0.8,bbox_to_anchor=(0.55,0.735)); panel_letter(ax,'a')
ax=axs[1]
ax.plot(Lg,prI,color=CI,lw=1.4); ax.plot(Lg,prM,color=CM,lw=1.0,ls='--')
for x in (3.88,5.35): ax.axvline(x,color='0.6',lw=0.6,ls=':')
ax.set_xlabel('L in (1, 0, L) (r.l.u.)'); ax.set_ylabel('optical-band intensity (arb.)'); ax.set_xlim(0,6); ax.margins(y=0.08)
ax.set_title('Different optical intensity',loc='left'); panel_letter(ax,'b')
ax=axs[2]
ax.plot(scan.dE_N2_N1,scan.C,color='0.35',lw=1.2)
ax.plot(-0.57,cI,'o',color=CI,ms=6,zorder=3); ax.plot(0.57,cM,'s',color=CM,ms=6,zorder=3)
ax.annotate('INS fit',(-0.57,cI),xytext=(-0.95,2.3),fontsize=8,color=CI,arrowprops=dict(arrowstyle='-',lw=0.6,color=CI))
ax.annotate('mirror',(0.57,cM),xytext=(0.75,1.6),fontsize=8,color=CM,arrowprops=dict(arrowstyle='-',lw=0.6,color=CM))
v=np.array([R[k]['dE'] for k in dfts]); ax.axvspan(v.min(),v.max(),color=CD,alpha=0.15,lw=0)
for x in v: ax.plot([x,x],[0.6,0.85],color=CD,lw=0.9)
ax.plot([R['NCPBE']['dE']]*2,[0.6,0.85],color='0.5',lw=0.9)
ax.text((v.min()+v.max())/2,4.55,'DFT+U, HSE06',color=CD,fontsize=7,ha='center'); ax.text(R['NCPBE']['dE'],0.95,'PBE',color='0.4',fontsize=7,ha='center')
ax.set_xlabel(r'$E_{N2}-E_{N1}$ (meV/Ni)'); ax.set_ylabel(r'$I_{opt}(1,0,3.88)\,/\,I_{opt}(1,0,5.35)$'); ax.set_ylim(0.55,4.85); ax.set_xlim(-1.6,1.55)
ax.set_title('Intensity ratio sets the balance',loc='left'); panel_letter(ax,'c')
# Methods:
# 1. Linear spin-wave theory for the six-shell Heisenberg model (each bond once, S = 1) with easy-plane D = 0.12 meV, A-type order k = (0,0,3/2), structure of Dey et al. (2021); Colpa diagonalisation.
# 2. INS fit: Rathnayaka et al. (2025) parameters; mirror: same J1, J3, J5, with J4 and J2+3J6 chosen to exchange E_N1-E_A and E_N2-E_A (J2 and J6 scaled together).
# 3. (a) four magnon branches along (1,0,L); (b) energy-integrated weight of the two upper branches, unpolarised cross-section, T = 0, no magnetic form factor.
# 4. (c) ratio of optical weight at L = 3.88 and 5.35 for models with fixed J1+J5 and Lambda, J4 scanned, J2 and J6 scaled; markers: INS fit and mirror.
# 5. Band and ticks: E_N2-E_N1 of the DFT settings (Tables 2-3), placed on the x axis only; their own Lambda and J1+J5 differ from the INS values.
fig.savefig(f'{out}/fig5_lswt.png'); fig.savefig('fig5_mirror_lswt.png'); print("fig5",{k:v for k,v in render_check(fig,final_width_in=7.2,min_pt=7).items() if v}); plt.close(fig)
print("C INS %.3f mirror %.3f"%(cI,cM))


# ---- notebook cell 51: final Fig 3 (cut PBE bars) ----

apply_figure_style(sizes=(9,8,7))
lab=['PBE','+U 5.0','+U 6.61','HSE $q$ 1$^3$','HSE $q$ 2$^3$']
fig,ax=plt.subplots(1,4,figsize=(7.2,2.8),gridspec_kw=dict(wspace=0.6))
for i,(a,(q,yl,ref,yr)) in enumerate(zip(ax,spec)):
    v=np.array([R[k][q] for k in keys]); vplot=v.copy()
    if yr: vplot=np.minimum(v,yr[1]*0.97)
    a.bar(range(5),vplot,color=col,width=0.65); a.axhline(ref,color='k',ls=':',lw=0.9); a.axhline(0,color='k',lw=0.5)
    if yr:
        a.set_ylim(*yr)
        if v[0]>yr[1]: a.text(0,yr[1]*0.80,('%.0f'%v[0]) if q=='B' else ('%.2f'%v[0]),ha='center',fontsize=7,rotation=90,va='top',bbox=dict(fc='white',ec='none',pad=0.5))
    a.set_xticks(range(5)); a.set_xticklabels(lab,rotation=55,ha='right',rotation_mode='anchor'); a.set_ylabel(yl)
    panel_letter(a,'abcd'[i],dx=-0.45)
# Methods:
# 1. Norm-conserving chain: four-state energies (FM, A, N1, N2) at the experimental structure, mapped with Eqs. (6a)-(6c); B_sat from Eq. (2), g = 2.23.
# 2. HSE06 with exact-exchange q meshes 1x1x1 and 2x2x2; PBE bars that exceed the axis are cut and labelled with their value.
# 3. Dotted lines: INS-derived combinations (Rathnayaka et al. 2025) and measured B_sat 36.0 T (Dey et al. 2020).
fig.savefig(f'{out}/fig3_chain.png'); print("fig3",{k:v for k,v in render_check(fig,final_width_in=7.2,min_pt=7).items() if v}); plt.close(fig)
import shutil; shutil.copy(f'{out}/fig3_chain.png','.cache_fig3.png') if False else None
from PIL import Image
sc=pathlib.Path(os.environ['CS_WORKDIR'])/'.cache'; sc.mkdir(exist_ok=True)
for f in ['fig3_chain.png','fig4_discriminant.png']:
    im=Image.open(f'{out}/{f}'); w=720; im.resize((w,round(im.height*w/im.width))).save(sc/('prev_'+f))
