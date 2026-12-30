import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({"text.usetex":True,"font.family":"serif","font.size":11,
 "text.latex.preamble":r"\usepackage[utf8]{inputenc}\usepackage[T1]{fontenc}\usepackage{lmodern}"})
I0=0.02; nVT=0.12; Ip=1.0; Vbr=-2.2
def I_dark(V):
    I=I0*(np.exp(V/nVT)-1)
    br=V<Vbr; I[br]+= -0.9*np.expm1((Vbr-V[br])/0.04)  # ruptura
    return I
V=np.linspace(-2.32,0.75,2000)
Id=I_dark(V); Il=Id-Ip
Voc=nVT*np.log(1+Ip/I0)
fig,ax=plt.subplots(figsize=(6.4,4.2))
ax.axhline(0,color='k',lw=0.8); ax.axvline(0,color='k',lw=0.8)
ax.plot(V,Id,color='0.45',lw=1.6,ls='--',label='A oscuras')
ax.plot(V,Il,color='C0',lw=1.8,label='Iluminado')
# regiones
ax.axvspan(Vbr+0.08,0,color='C2',alpha=0.08)
ax.axvspan(0,Voc,color='C1',alpha=0.12)
m=(V>=0)&(V<=Voc); ax.plot(V[m],Il[m],color='C1',lw=3)
ax.annotate('',xy=(-0.25,-Ip),xytext=(-0.25,0),arrowprops=dict(arrowstyle='<->',lw=0.9))
ax.text(-0.22,-Ip/2,r'$I_p$',va='center')
ax.plot([0],[-Ip],'o',color='C1',ms=4); ax.plot([Voc],[0],'o',color='C1',ms=4)
ax.text(0.03,-Ip-0.12,r'$I_{sc}\approx -I_p$',fontsize=9,va='top')
ax.text(Voc+0.02,0.08,r'$V_{oc}$',fontsize=10)
ax.text(-1.1,0.62,'Modo fotoconductivo\n(polarización inversa)',ha='center',fontsize=9,color='C2')
ax.text(Voc/2,-1.65,'Modo\nfotovoltaico\n(sin polarizar)',ha='center',fontsize=9,color='C1')
ax.axvspan(Voc,1.15,color='0.5',alpha=0.08)
ax.text(0.92,0.45,'Polarización\ndirecta',ha='center',fontsize=9)
ax.text(-2.15,-1.9,'Ruptura',fontsize=9,va='bottom')
ax.set_xlim(-2.35,1.15); ax.set_ylim(-2.1,1.4)
ax.set_xticks([]); ax.set_yticks([])
ax.text(1.13,-0.08,r'$V$',ha='right',va='top'); ax.text(0.03,1.37,r'$I$',va='top')
for sp in ax.spines.values(): sp.set_visible(False)
ax.legend(loc='upper left',frameon=False,fontsize=9)
fig.tight_layout(); fig.savefig('curvas_IV_fotodiodo.png',dpi=300)
