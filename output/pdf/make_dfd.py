"""Render the logical DFD with explicit layout for legible printed labels."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,Ellipse,FancyArrowPatch
F=Path(__file__).resolve().parent/'figures'
fig,ax=plt.subplots(figsize=(7.2,7.1))
ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis('off')
fig.subplots_adjust(left=.01,right=.99,bottom=.01,top=.99)
color='#263746'
def node(x,y,w,h,text,kind='box'):
    if kind=='process': p=Ellipse((x,y),w,h,facecolor='#F1F4F6',edgecolor=color,lw=1)
    else: p=FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='square,pad=0.008',facecolor='white',edgecolor=color,lw=1)
    ax.add_patch(p);ax.text(x,y,text,ha='center',va='center',fontsize=9,color='#15212A')
    if kind=='store':
        ax.plot([x-w/2+.015,x-w/2+.015],[y-h/2,y+h/2],color=color,lw=.8)
def edge(a,b,label='',offset=(0,0),both=False):
    ax.add_patch(FancyArrowPatch(a,b,arrowstyle='<->' if both else '-|>',mutation_scale=10,color=color,lw=.9))
    if label:
        ax.text((a[0]+b[0])/2+offset[0],(a[1]+b[1])/2+offset[1],label,ha='center',va='center',fontsize=7.5,bbox=dict(facecolor='white',edgecolor='none',pad=1.8))
node(.17,.90,.27,.08,'Source publishers\nOperator-selected files')
node(.17,.69,.29,.13,'P1: Prepare corpus\nExtract / chunk / embed','process')
node(.17,.43,.27,.10,'D1: Reference store\nDocuments + chunks','store')
node(.51,.90,.26,.08,'Authenticated user\nQuestion / history')
node(.51,.48,.31,.19,'P2: Online processing\nRate limit + safety\nRetrieve + generate\nFixed response paths','process')
node(.83,.69,.28,.11,'Hosted model APIs\nEmbeddings / generation')
node(.84,.39,.24,.08,'D2: Redis\nRequest timestamps','store')
node(.51,.17,.29,.13,'P3: Session operations\nPersist / read /\nsoft-delete','process')
node(.84,.17,.24,.10,'D3: Conversation store\nSessions + messages','store')
edge((.17,.85),(.17,.76),'Reference files',(.075,0))
edge((.17,.62),(.17,.49),'Metadata +\nchunk vectors',(.085,0))
edge((.32,.69),(.68,.69),'Chunks / vectors',(-.145,.025),True)
edge((.51,.85),(.51,.58),'JWT + request\nResponse events',(.07,0),True)
edge((.31,.44),(.35,.47),'Passages',(-.015,.047))
edge((.66,.53),(.76,.63),'Text / vectors /\nanswer',(.08,.01),True)
edge((.66,.44),(.71,.40),'Window\ncheck',(-.06,-.045),True)
edge((.51,.38),(.51,.24),'Turns + provenance /\nhistory operations',(.12,0),True)
edge((.66,.17),(.71,.17),'Records',(.015,-.07),True)
ax.text(.5,.025,'Arrows represent data exchanges. D1-D3 are logical stores; D1 and D3 share PostgreSQL.',ha='center',fontsize=7.4)
fig.savefig(F/'dfd.pdf');fig.savefig(F/'dfd.png',dpi=180)
print('Rendered logical DFD.')
