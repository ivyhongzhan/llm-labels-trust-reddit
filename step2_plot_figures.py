"""Run after step1 from the same directory. Requires matplotlib and numpy."""
import csv
from pathlib import Path
from statistics import median
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Arial','Helvetica','DejaVu Sans'],
 'font.size':9,'axes.titlesize':11,'axes.titleweight':'bold','axes.labelsize':10,
 'xtick.labelsize':8.5,'ytick.labelsize':8.5,'legend.fontsize':8.5,
 'axes.spines.top':False,'axes.spines.right':False,'grid.alpha':.25,'grid.linestyle':'--',
 'axes.axisbelow':True,'pdf.fonttype':42,'legend.frameon':False})
blue,orange,green,gold,grey='#0072B2','#D55E00','#009E73','#E69F00','#4D4D4D'
out=Path('figures')
out.mkdir(exist_ok=True)
def data(i):
    with open(f'metrics/fig{i}_data.csv') as f:
        return list(csv.DictReader(f))
def finish(fig,i):
    for ext in ('pdf','png'):
        fig.savefig(out/f'Figure{i}.{ext}',dpi=600)
    plt.close(fig)
    print('Saved Figure',i)
def layout(height,cols=2):
    return plt.subplots(1,cols,figsize=(7.2,height),constrained_layout=True)
def pct(n,d):
    return 100*int(n)/int(d)
def handle(color,marker,label):
    return Line2D([],[],color=color,marker=marker,ls='',label=label)

r=data(1)
fig,(a,b)=layout(4.3)
for j,(metric,color) in enumerate(zip(['Trust','Distrust','Gap'],[blue,orange,grey])):
    for i,g in enumerate(['Record','Leave one out','Equal','Equal 100+']):
        v=next(x for x in r if x['metric']==metric and x['group']==g)
        x=i+(j-1)*.24
        if v['value']:
            val=float(v['value'])
            a.bar(x,val,.21,color=color,label=metric if i==0 else None)
            if j==2:a.text(x,val+.5,f'{val:.1f}',ha='center',fontsize=8)
        else:
            lo,hi=float(v['low']),float(v['high'])
            a.errorbar(x,(lo+hi)/2,yerr=(hi-lo)/2,color=color,capsize=2)
            if j==2:a.text(x,hi+1,f'{lo:.1f}–{hi:.1f}',ha='center',fontsize=8)
a.set(xticks=range(4),xticklabels=['Record\n(39)','Leave\none out','Equal\n(39)','Equal\n(35)'],ylabel='Share (%) or gap (pp)',ylim=(0,46))
a.set_title('A   Weighting sensitivity',loc='left')
a.legend(ncol=2,loc='upper left')
v=[x for x in r if x['group']=='Contribution']
display_names = {"aitools": "AITools", "claude": "Claude"}
for i,x in enumerate(v[:10]):
    val=float(x['value'])
    b.barh(i,val,color="#48566A" if val<0 else "#9673A6")
    b.text(val+(.08 if val>0 else -.08),i,f'{val:+.2f}',ha='left' if val>0 else 'right',va='center',fontsize=8.5)
b.set(yticks=range(10),yticklabels=['r/'+display_names.get(x['metric'].casefold(), x['metric']) for x in v[:10]],xlim=(-10.8,3.6),xlabel='Contribution (pp)')
b.invert_yaxis()
b.set_title('B   Community contributions',loc='left')
b.axvline(0,color=grey,lw=.7)
b.text(.02,.02,f"All 39: {sum(float(x['value']) for x in v):+.2f} pp",transform=b.transAxes)
a.grid(axis='y');b.grid(axis='x')
finish(fig,1)

r=data(2)
fields=list(dict.fromkeys(x['field'] for x in r))
fig,axes=plt.subplots(2,1,figsize=(7.2,7.7),constrained_layout=True,gridspec_kw={'height_ratios':[6,7]})
styles={2:(orange,'^'),6:(gold,'s'),5:(blue,'D')}
for ax,side in zip(axes,['Trust','Distrust']):
    block=[x for x in r if x['side']==side]
    dims=[x['dimension'] for x in sorted((v for v in block if v['field']==fields[5] and v['sample']=='FULL'),key=lambda x:-float(x['pct']))]
    for i,d in enumerate(dims):
        spans=[]
        for j,s in enumerate(['FULL','STRICT']):
            y=i+(-.17 if j==0 else .17)
            values={x['field']:float(x['pct']) for x in block if x['sample']==s and x['dimension']==d}
            lo,hi=min(values.values()),max(values.values())
            spans.append(f'{hi-lo:.1f}')
            ax.plot([lo,hi],[y,y],color=grey,lw=.9)
            for k in [0,1,3,4,2,6,5]:
                c,m=styles.get(k,(grey,'o'))
                ax.plot(values[fields[k]],y,m,ms=4,mfc='white' if j else c,mec=c)
        ax.text(102,i,' / '.join(spans),va='center',fontsize=8.5)
    ax.set(yticks=range(len(dims)),yticklabels=dims,xlim=(-1,121),xticks=range(0,101,20),ylim=(len(dims)-.5,-.65))
    ax.set_title(side+' dimensions',loc='left')
    ax.set_title('Range (pp)\nFULL / STRICT',loc='right',fontsize=8.5)
    ax.grid(axis='x')
axes[1].set_xlabel('Conditional occurrence (%)')
axes[0].legend(handles=[handle(grey,'o','FULL (filled)'),
    Line2D([],[],color=grey,marker='o',mfc='white',ls='',label='STRICT (open)')],
    loc='upper center',bbox_to_anchor=(.5,-.10),ncol=2)
axes[1].legend(handles=[handle(blue,'D',fields[5]),handle(orange,'^',fields[2]),handle(gold,'s',fields[6]),handle(grey,'o','Other fields')],loc='upper center',bbox_to_anchor=(.5,-.22),ncol=2)
finish(fig,2)

r=data(3)
fig,axes=layout(6.4)
for ax,side in zip(axes,['Trust','Distrust']):
    rules=(['Competence first'] if side=='Trust' else [])+['Top set','Strict order']
    names=[]
    for i,f in enumerate(fields):
        for j,s in enumerate(['FULL','STRICT']):
            y=3*i+j
            names.append((y,f.replace('GPT-','')+'  '+('F' if j==0 else 'S')))
            for k,rule in enumerate(rules):
                x=next(x for x in r if (x['sample'],x['side'],x['field'],x['rule'])==(s,side,f,rule))
                ax.barh(y+(k-(len(rules)-1)/2)*.27,pct(x['n'],x['total']),height=.25,color={'Competence first':green,'Top set':blue,'Strict order':orange}[rule],label=rule if y==0 else None)
    ax.set(yticks=[v for v,l in names],yticklabels=[l for v,l in names],xlim=(0,102),xlabel='Eligible communities (%)')
    ax.invert_yaxis();ax.grid(axis='x')
    ax.set_title(('A   Trust (29 / 29)' if side=='Trust' else 'B   Distrust (24 / 20)'),loc='left')
    ax.legend(loc='upper center',bbox_to_anchor=(.5,-.09))
finish(fig,3)

r=data(4)
fig=plt.figure(figsize=(7.2,6.4),constrained_layout=True)
gs=fig.add_gridspec(2,2,width_ratios=[1.1,1])
a=fig.add_subplot(gs[:,0]);b=fig.add_subplot(gs[0,1]);c=fig.add_subplot(gs[1,1])
v=sorted([x for x in r if x['sample']=='FULL' and x['panel']=='A'],key=lambda x:-pct(x['rev7'],x['n']))
for j,(key,color,label) in enumerate([('rev7',blue,'Seven fields'),('rev5',orange,'Five non-nano fields')]):
    a.barh(np.arange(13)+(j-.5)*.35,[pct(x[key],x['n']) for x in v],height=.33,color=color,label=label)
    overall=100*sum(int(x[key]) for x in v)/sum(int(x['n']) for x in v)
    a.axvline(overall,color=color,ls='--',lw=1,label=f'Overall {overall:.1f}%')
a.set(yticks=range(13),yticklabels=[x['item'] for x in v],xlabel='Reversal rate (%)')
a.invert_yaxis();a.set_title('A   By dimension · FULL',loc='left')
a.legend(loc='upper center',bbox_to_anchor=(.5,-.08))
for j,(s,color) in enumerate([('FULL',blue),('STRICT',orange)]):
    v=[x for x in r if x['sample']==s and x['panel']=='B']
    vals=[pct(x['rev'],x['n']) for x in v]
    b.plot(range(4),vals,marker=['o','s'][j],color=color,label=s)
    b.annotate(f'{vals[-1]:.1f}%',(3,vals[-1]),xytext=(-2,13 if j==0 else -15),textcoords='offset points',ha='right',color=color)
    v=[x for x in r if x['sample']==s and x['panel']=='C']
    vals=[pct(x['rev'],x['n']) for x in v]
    base=next(pct(x['rev'],x['n']) for x in v if x['item']=='0|1|3|4|5')
    c.scatter(j+np.linspace(-.12,.12,21),sorted(vals),s=11,color=grey)
    c.scatter(j-.12,base,color=orange,marker='D',s=30)
    med=median(vals)
    c.hlines(med,j-.22,j+.22,color=blue)
    for value in [base,med]:c.text(j+.24,value,f'{value:.1f}',fontsize=8.5,va='center')
b.set(xticks=range(4),xticklabels=['<1','1–<5','5–<10','≥10'],xlabel='Absolute reference gap (pp)',ylabel='Reversals (%)',ylim=(0,100))
b.set_title('B   By reference gap',loc='left');b.legend()
c.set(xticks=[0,1],xticklabels=['FULL','STRICT'],ylabel='Reversals (%)',xlim=(-.4,1.7))
c.set_title('C   Five-field subsets',loc='left')
c.legend(handles=[handle(orange,'D','Both nano fields omitted'),Line2D([],[],color=blue,label='Median')],loc='upper center',bbox_to_anchor=(.5,-.14))
for ax in [a,b,c]:ax.grid(axis='x' if ax==a else 'y')
finish(fig,4)
