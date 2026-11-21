"""Regenerate plots from the bundled historical benchmark snapshot."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
root=Path(__file__).resolve().parent
results=json.loads((root/'benchmark_snapshot.json').read_text())['results']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(figsize=(7.2,3.7),layout='constrained')
for group,y,color,label in [('in_corpus',1,'#285A78','In-corpus (n=30)'),('out_of_corpus',0,'#9A5727','Out-of-corpus (n=8)')]:
    vals=[r['top_similarity_unfiltered'] for r in results if r['kind']==group]
    jitter=np.linspace(-.17,.17,len(vals))
    ax.scatter(vals,y+jitter,s=38,color=color,edgecolor='white',linewidth=.5,zorder=3,label=label)
ax.axvline(.65,color='#222222',linestyle='--',linewidth=1.2,label='Acceptance floor: 0.65')
ax.set_yticks([0,1],['Out-of-corpus','In-corpus'])
ax.set_ylim(-.5,1.5);ax.set_xlim(.25,.85)
ax.set_xlabel('Top cosine similarity before threshold filtering')
ax.grid(axis='x',color='#DDDDDD',linewidth=.6)
ax.legend(loc='upper left',fontsize=9)
fig.savefig(root/'figures/benchmark_similarity.pdf')
fig.savefig(root/'figures/benchmark_similarity.png',dpi=180)
plt.close(fig)
fig,ax=plt.subplots(figsize=(7.2,3.8),layout='constrained')
labels=['Embedding','Vector retrieval','First token','Generated answer']
p50=[714.7,46.2,1129.3,2512.2];p95=[950,48.1,2239.7,3981]
x=np.arange(4)
ax.barh(x+.16,p50,height=.30,color='#2B5973',label='p50')
ax.barh(x-.16,p95,height=.30,color='#A8BBC6',label='p95')
ax.set_yticks(x,labels);ax.invert_yaxis()
ax.set_xlabel('Milliseconds (recorded run: 3 September 2026)')
ax.set_xlim(0,4700);ax.grid(axis='x',alpha=.25);ax.set_axisbelow(True)
for i,(a,b) in enumerate(zip(p50,p95)):
    ax.text(a+45,i+.16,f'{a:.1f}',va='center',fontsize=9)
    ax.text(b+45,i-.16,f'{b:.1f}',va='center',fontsize=9)
ax.legend(loc='lower right')
fig.savefig(root/'figures/benchmark_latency.pdf')
fig.savefig(root/'figures/benchmark_latency.png',dpi=180)
print('Generated two charts from the historical benchmark evidence.')
