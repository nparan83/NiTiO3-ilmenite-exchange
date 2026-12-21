import numpy as np, matplotlib.pyplot as plt
from matplotlib.lines import Line2D
plt.rcParams.update({'font.size':9,'axes.linewidth':0.8,'mathtext.default':'regular'})
gmu=2.23*0.0578838
def comb(e1,e3,e4): return dict(j15=(e1-e3-e4)/6, j4=(e1+e3-e4)/12, c=(e1-e3+e4)/2, B=2*e1/gmu, n1=e3, n2=e4)
# four-state energies (meV/Ni): FM-A, N1-A, N2-A ; sources: rev_final.txt, v28, v27, v29/v30, v34, v37/38, v43
S={'U5':(3.666,0.194,0.576),'U661':(2.6099,-0.1917,0.1484),'Ti2':(1.8509,0.3908,0.7921),'Ti4':(1.2195,0.9273,1.4156),
   'Ti6':(0.7638,1.3909,1.9954),'O6':(0.9226,-0.2245,0.0177),'U5Ti4':(1.8903,1.6540,2.2348),'U5Ti33':(2.1516,1.4174,1.9534),
   'NCPBE':(10.041,2.381,1.797),'NCU5':(3.3976,0.7428,1.0917),'NCU661':(2.432,0.182,0.493),'HSEq1':(2.1597,2.0582,2.4307),
   'HSEq2':(2.1178,2.6516,2.8624),'INS':(2.43,2.07,1.50)}
R={k:comb(*v) for k,v in S.items()}
# ---------- Fig 2: on-site corrections (PAW) ----------
fig,ax=plt.subplots(1,3,figsize=(7.2,2.6))
uti=[0,2,4,6]; k661=['U661','Ti2','Ti4','Ti6']; u5x=[0,3.3,4]; k5=['U5','U5Ti33','U5Ti4']
for a,(q,yl,ref,tt) in zip(ax,(('j15',r'$J_1+J_5$ (meV)',-0.19,'(a)'),('B',r'$B_{\rm sat}$ (A-type est.) (T)',36.0,'(b)'),('j4',r'$J_4$ (meV)',0.25,'(c)'))):
    a.plot(uti,[R[k][q] for k in k661],'o-',color='#4C72B0',ms=4.5,lw=1.2)
    a.plot(u5x,[R[k][q] for k in k5],'s--',color='#DD8452',ms=4.5,lw=1.2)
    a.plot([0],[R['O6'][q]],'D',mfc='white',mec='#d62728',mew=1.3,ms=6)
    a.axhline(ref,color='k',ls=':',lw=0.9); a.axhline(0,color='0.6',lw=0.5) if q!='B' else None
    a.set_xlabel(r'$U_{\rm Ti}$ (eV)'); a.set_ylabel(yl); a.set_title(tt,loc='left',fontsize=9); a.set_xticks([0,2,4,6]); a.tick_params(labelsize=8)
ax[1].text(5.9,37.0,'exp. 36.0 T',ha='right',fontsize=7)
ax[0].legend(handles=[Line2D([],[],marker='o',color='#4C72B0',ms=4,label=r'$U_{\rm Ni}$ = 6.61 eV'),
    Line2D([],[],marker='s',ls='--',color='#DD8452',ms=4,label=r'$U_{\rm Ni}$ = 5.0 eV'),
    Line2D([],[],marker='D',ls='',mfc='white',mec='#d62728',ms=5,label=r'$U_{\rm Ni}$ = 6.61, +$U_{\rm O}$ = 6'),
    Line2D([],[],ls=':',color='k',label='INS / exp.')],fontsize=6.5,frameon=False,loc='upper right')
plt.tight_layout(); plt.savefig('fig2_onsite.png',dpi=400); plt.close()
# ---------- Fig 3: NC chain ----------
keys=['NCPBE','NCU5','NCU661','HSEq1','HSEq2']; lab=['PBE','+$U$\n5.0','+$U$\n6.61','HSE\n$q1^3$','HSE\n$q2^3$']
col=['#7f7f7f','#8DA0CB','#4C72B0','#98DF8A','#2ca02c']
fig,ax=plt.subplots(1,4,figsize=(7.2,2.7))
for a,(q,yl,ref,tt) in zip(ax,(('j15',r'$J_1+J_5$ (meV)',-0.19,'(a)'),('j4',r'$J_4$ (meV)',0.25,'(b)'),('c',r'$J_2+3J_6$ (meV)',0.93,'(c)'),('B',r'$B_{\rm sat}$ (T)',36.0,'(d)'))):
    v=[R[k][q] for k in keys]; a.bar(range(5),v,color=col,width=0.65); a.axhline(ref,color='k',ls=':',lw=0.9); a.axhline(0,color='k',lw=0.5)
    a.set_xticks(range(5)); a.set_xticklabels(lab,fontsize=6,rotation=0); a.set_title(tt+' '+yl,loc='left',fontsize=8); a.tick_params(axis='y',labelsize=7.5)
ax[1].set_ylim(0,0.95); ax[2].set_ylim(0,5.1); ax[3].set_ylim(0,165)
plt.tight_layout(); plt.savefig('fig3_chain.png',dpi=400); plt.close()
# ---------- Fig 4: discriminant map ----------
fig,ax=plt.subplots(figsize=(6.6,3.7))
pts=[('U5','PAW $U_{Ni}$ 5.0','#bdbdbd','o'),('U661','PAW $U_{Ni}$ 6.61','#636363','o'),
     ('Ti2','+$U_{Ti}$ 2','#9ecae1','o'),('Ti4','+$U_{Ti}$ 4','#4292c6','o'),('Ti6','+$U_{Ti}$ 6','#08519c','o'),
     ('O6','+$U_{O}$ 6','#d62728','D'),('U5Ti33','$U_{Ni}$ 5.0 + $U_{Ti}$ 3.3','#fdae6b','s'),('U5Ti4','$U_{Ni}$ 5.0 + $U_{Ti}$ 4','#e6550d','s'),
     ('NCPBE','NC PBE','white','^'),('NCU5','NC PBE+$U$ 5.0','#c7e9c0','^'),('NCU661','NC PBE+$U$ 6.61','#74c476','^'),
     ('HSEq1','NC HSE06, $q$ 1$^3$','#a1d99b','v'),('HSEq2','NC HSE06, $q$ 2$^3$','#238b45','v')]
for k,l,c,m in pts: ax.plot(R[k]['n1'],R[k]['n2'],m,mfc=c,mec='k',mew=0.6,ms=6.5,ls='',label=l)
ax.plot(R['INS']['n1'],R['INS']['n2'],'*',mfc='gold',mec='k',ms=14,mew=0.7,ls='',label='INS (Rathnayaka et al.)')
lim=[-0.5,3.2]; ax.plot(lim,lim,'k-',lw=0.6); ax.fill_between(lim,lim,[-0.5,-0.5],color='0.93',zorder=0)
ax.set_xlim(lim); ax.set_ylim(lim); ax.set_aspect('equal')
ax.set_xlabel(r'$E_{\rm N1}-E_{\rm A}$ (meV/Ni)'); ax.set_ylabel(r'$E_{\rm N2}-E_{\rm A}$ (meV/Ni)')
ax.text(3.1,-0.35,r'$E_{\rm N2}<E_{\rm N1}$ ($J_2+3J_6<6J_4$)',ha='right',fontsize=7.5)
ax.legend(fontsize=9,frameon=False,loc='center left',bbox_to_anchor=(1.02,0.5),handletextpad=0.3,labelspacing=0.45)
ax.tick_params(labelsize=8)
plt.tight_layout(); plt.savefig('fig4_discriminant.png',dpi=400); plt.close()
for k in R: print(k, {q:round(v,3) for q,v in R[k].items()})
