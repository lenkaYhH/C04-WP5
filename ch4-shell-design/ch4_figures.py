"""Chapter 4 figures: shell load sketch and buckling stress vs wall thickness."""
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, FancyArrowPatch, Arc
import shell_sizing as s

INK='#2b2b2b'; MUTED='#6b6b6b'
BLUE,ORANGE,AQUA='#2a78d6','#eb6834','#1baf7a'
plt.rcParams.update({'font.size':10,'axes.edgecolor':MUTED,'axes.labelcolor':INK,'xtick.color':MUTED,'ytick.color':MUTED})

# ---------- Figure 1: loads and dimensions ----------
fig,ax=plt.subplots(figsize=(7.2,5.4))
R,L=0.4685,2.0; w=0.035
for x in (-R,R-w): ax.add_patch(Rectangle((x,0),w,L,fc='#cfe0f5',ec=BLUE,lw=1.2))
ax.plot([-R,R],[L,L],color=BLUE,lw=0.8,ls=':')
# base: clamped to the launch adapter
ax.add_patch(Rectangle((-R-0.15,-0.1),2*R+0.3,0.1,fc='white',ec=INK,lw=1,hatch='////'))
ax.text(0,-0.2,'launch adapter (base)',ha='center',va='top',fontsize=9,color=MUTED)
# axial load on top
for x in np.linspace(-R+w/2,R-w/2,6):
    ax.annotate('',(x,L+0.02),(x,L+0.32),arrowprops=dict(arrowstyle='->',color=INK,lw=1.3))
ax.text(0,L+0.40,r'Axial load $P = m\,g\,n_{ax}$ ($6g$)',ha='center',fontsize=10,color=INK)
# lateral load at mid-height
ax.annotate('',(-R-0.01,L/2),(-R-0.55,L/2),arrowprops=dict(arrowstyle='->',color=INK,lw=2))
ax.text(-R-0.57,L/2+0.1,'Lateral load\n'+r'$F = m\,g\,n_{lat}$ ($7.5g$)',ha='left',fontsize=10,color=INK)
ax.plot([-R-0.6,R+0.3],[L/2,L/2],color=MUTED,lw=0.6,ls='--')
# base moment (curved arrow)
ax.add_patch(FancyArrowPatch((R+0.25,0.55),(R+0.25,0.12),connectionstyle='arc3,rad=-0.6',arrowstyle='->',mutation_scale=14,color=INK,lw=1.6))
ax.text(R+0.52,0.33,r'$M = F\cdot L/2$'+'\nat the base',va='center',fontsize=10,color=INK)
# dimensions
ax.annotate('',(-R,-0.5),(R,-0.5),arrowprops=dict(arrowstyle='<->',color=MUTED,lw=0.9))
ax.text(0,-0.56,r'$2R$ = 937 mm',ha='center',va='top',fontsize=10,color=INK)
ax.annotate('',(R+0.12,0),(R+0.12,L/2),arrowprops=dict(arrowstyle='<->',color=MUTED,lw=0.9))
ax.text(R+0.15,0.75,r'$L/2$',va='center',fontsize=10,color=INK)
ax.annotate('',(-R-0.72,0),(-R-0.72,L),arrowprops=dict(arrowstyle='<->',color=MUTED,lw=0.9))
ax.text(-R-0.77,0.45,r'$L$ = 2.0 m',rotation=90,ha='right',va='center',fontsize=10,color=INK)
ax.annotate(r'wall thickness $t_1$',(R-w/2,1.6),(R+0.18,1.6),fontsize=10,color=INK,va='center',arrowprops=dict(arrowstyle='->',color=MUTED,lw=0.9))
ax.text(0,1.45,'right wall is\ncompressed most',ha='center',fontsize=8.5,color=MUTED)
ax.set_xlim(-1.45,1.6); ax.set_ylim(-0.8,2.6); ax.set_aspect('equal'); ax.axis('off')
fig.savefig('shell_loads.png',dpi=250,bbox_inches='tight'); plt.close(fig)

# ---------- Figure 2: stress vs thickness (Al 7075-T6) ----------
mat=s.MATERIALS['Al 7075-T6']
t=np.linspace(0.8e-3,3.2e-3,600)
m=s.M_OTHER+s.shell_mass(t,mat,False)
sa=s.applied_stress(t,m)/1e6
mp=s.M_OTHER+s.shell_mass(t,mat,True)
sap=s.applied_stress(t,mp)/1e6
sc0=s.shell_buckling_stress(t,mat,0.0)/1e6
sc4=s.shell_buckling_stress(t,mat,s.P_BUCKLING)/1e6
sae=s.ae1222_stress(t,mat)/1e6
T=t*1e3
fig,ax=plt.subplots(figsize=(7.2,4.4))
ax.plot(T,sa,color=INK,lw=2,label=r'Applied $\sigma_{app}$, no pressure')
ax.plot(T,sap,color=MUTED,lw=1.6,ls=':',label=r'Applied $\sigma_{app}$, 4 bar (incl. caps)')
ax.plot(T,sc0,color=BLUE,lw=2,label=r'$\sigma_{cr}$, classical, no pressure')
ax.plot(T,sc4,color=ORANGE,lw=2,ls='--',label=r'$\sigma_{cr}$, classical, 4 bar')
ax.plot(T,sae,color=AQUA,lw=2,ls='-.',label=r'$\sigma_{cr}$, AE1222-II, no pressure')
def cross(c,ap=None):
    ap=sa if ap is None else ap
    i=np.argmax(c>=ap); return T[i],ap[i]
for c,ap,lab,col,dx,dy in ((sc4,sap,'1.23 mm → 1.3 mm\n(4 bar)',ORANGE,-0.12,185),(sc0,sa,'1.73 mm → 1.8 mm\n(no pressure)',BLUE,0.05,45),(sae,sa,'2.24 mm → 2.3 mm\n(AE1222-II)',AQUA,0.25,45)):
    x,y=cross(c,ap); ax.plot(x,y,'o',ms=8,mfc='white',mec=col,mew=2,zorder=5)
    ax.annotate(lab,(x,y),(x+dx,y+dy),fontsize=9,color=INK,ha='center',arrowprops=dict(arrowstyle='-',color=MUTED,lw=0.7))
ax.set_xlabel(r'Wall thickness $t_1$ [mm]'); ax.set_ylabel('Stress [MPa]')
ax.set_ylim(0,500); ax.set_xlim(0.8,3.2)
ax.grid(True,color='#e6e6e3',lw=0.7); ax.set_axisbelow(True)
for sp in ('top','right'): ax.spines[sp].set_visible(False)
ax.legend(frameon=False,fontsize=9,loc='upper center',bbox_to_anchor=(0.5,-0.15),ncol=2)
fig.savefig('shell_buckling_vs_t.png',dpi=250,bbox_inches='tight'); plt.close(fig)
for c,ap,n in ((sc0,sa,'no p'),(sc4,sap,'4bar'),(sae,sa,'ae1222')): print(n,cross(c,ap))
