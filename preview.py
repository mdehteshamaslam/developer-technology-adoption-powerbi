"""Static portfolio preview from verified aggregate data, not a PBIX screenshot."""
import csv,json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,Rectangle
ROOT=Path(__file__).resolve().parents[1]
Q=json.loads((ROOT/'quality/quality_report.json').read_text())['category_totals']['Languages']
def read(p):
    with (ROOT/p).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
rows=[r for r in read('quality/all_cohort_summary.csv') if r['Category']=='Languages']
co=[r for r in read('raw/coverage_extract.csv') if r['Category']=='Languages']
focus={r['Cohort']:r for r in read('raw/technology_extract.csv') if r['Category']=='Languages' and r['Technology']=='Rust'}
INK='#203047';NAVY='#162843';MUTED='#60738b';BLUE='#567fbd';TEAL='#158b85';PURPLE='#7754a6';BG='#eef3f8';LINE='#dae3ed'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':INK,'axes.titlecolor':INK,'axes.labelcolor':MUTED,'xtick.color':MUTED,'ytick.color':MUTED})
fig=plt.figure(figsize=(16,10.2),dpi=110,facecolor=BG)
def box(x,y,w,h,color='white',edge=LINE,radius=.01):
    p=FancyBboxPatch((x,y),w,h,boxstyle=f'round,pad=0,rounding_size={radius}',transform=fig.transFigure,facecolor=color,edgecolor=edge,linewidth=1,zorder=-2);fig.patches.append(p)
def txt(x,y,t,size=10,col=INK,weight='normal',ha='left'):
    fig.text(x,y,t,fontsize=size,color=col,fontweight=weight,ha=ha,va='center')
box(0,.874,1,.126,NAVY,NAVY,0);box(0,.869,1,.006,'#53c4ad','#53c4ad',0)
txt(.034,.966,'TECHNOLOGY STRATEGY / DEVELOPER ECOSYSTEM',10,'#a4ded3','bold')
txt(.034,.925,'StackScope',30,'white','bold')
txt(.034,.891,'Technology use and future interest for a training and tooling roadmap',12,'#d0dbea')
txt(.967,.952,'STACK OVERFLOW SURVEY ARCHIVE',10,'#c3d3e8','bold','right')
txt(.967,.915,'2025 Developer Survey',17,'white','bold','right')
txt(.036,.842,'Languages  ·  All respondents  ·  Paired-answer analysis  ·  Extracted 25 Dec 2026',11,MUTED,'bold')
def kpi(x,title,v,note,color):
    box(x,.717,.222,.105);fig.patches.append(Rectangle((x,.817),.222,.005,transform=fig.transFigure,color=color,zorder=-1))
    txt(x+.014,.8,title,11,MUTED,'bold');txt(x+.014,.767,v,26,NAVY,'bold');txt(x+.014,.733,note,9.5,MUTED)
kpi(.035,'Paired-answer respondents',f"{Q['Paired']:,}",f"{Q['CoverageRate']:.1%} of {Q['Respondents']:,} archive rows",TEAL)
kpi(.271,'Most used technology',Q['TopUsed']['Technology'],f"{Q['TopUsed']['Used']:,} used · {Q['TopUsed']['UsedRate']:.1%}",BLUE)
kpi(.507,'Most desired technology',Q['TopWanted']['Technology'],f"{Q['TopWanted']['Wanted']:,} wanted · {Q['TopWanted']['WantedRate']:.1%}",TEAL)
kpi(.743,'Largest new-interest pool',Q['TopNewInterest']['Technology'],f"{Q['TopNewInterest']['NewInterest']:,} wanted, not used · {Q['TopNewInterest']['NewInterestRate']:.1%}",PURPLE)
box(.035,.235,.46,.464);box(.509,.235,.456,.464)
txt(.05,.679,'Technology demand landscape',15,NAVY,'bold')
txt(.05,.651,'Top eight languages by current use · paired-base shares',10,MUTED)
txt(.524,.679,'Cohort comparison: Rust',15,NAVY,'bold')
txt(.524,.651,'Current vs desired use by disjoint cohort',10,MUTED)
for x in [.05,.524]:
    fig.patches.append(Rectangle((x,.626),.009,.011,transform=fig.transFigure,color=BLUE));txt(x+.014,.631,'Used',10,MUTED,'bold')
    fig.patches.append(Rectangle((x+.068,.626),.009,.011,transform=fig.transFigure,color=TEAL));txt(x+.082,.631,'Wanted',10,MUTED,'bold')
top=sorted(rows,key=lambda x:int(x['Used']),reverse=True)[:8]
def chart(ax,names,used,wanted,labelsize=9.7):
    ys=list(range(len(names)));ax.barh([y-.17 for y in ys],used,height=.28,color=BLUE);ax.barh([y+.17 for y in ys],wanted,height=.28,color=TEAL)
    ax.set_yticks(ys,names);ax.invert_yaxis();ax.set_xlim(0,100);ax.set_xticks([0,25,50,75,100],['0%','25%','50%','75%','100%'])
    ax.grid(axis='x',alpha=.2);ax.set_axisbelow(True);ax.spines[:].set_visible(False);ax.tick_params(axis='y',length=0,labelsize=labelsize)
    for i,(u,w) in enumerate(zip(used,wanted)):
        ax.text(u+1.0,i-.17,f'{u:.1f}%',va='center',fontsize=8.5,color=BLUE,fontweight='bold')
        ax.text(w+1.0,i+.17,f'{w:.1f}%',va='center',fontsize=8.5,color=TEAL,fontweight='bold')
ax=fig.add_axes([.184,.272,.284,.333],facecolor='white')
chart(ax,[r['Technology'].replace(' (all shells)','') for r in top],[float(r['UsedRate'])*100 for r in top],[float(r['WantedRate'])*100 for r in top])
short={'Data & AI professionals':'Data & AI','Full-stack professionals':'Full-stack','Back-end professionals':'Back-end','Front-end professionals':'Front-end','Platform & DevOps professionals':'Platform & DevOps','Other professional developers':'Other professional','Other respondents':'Other respondents'}
ax2=fig.add_axes([.666,.272,.271,.333],facecolor='white')
chart(ax2,[short[r['Cohort']]+' ('+f"{int(r['Paired']):,}"+')' for r in co],
    [int(focus[r['Cohort']]['Used'])/int(r['Paired'])*100 for r in co],[int(focus[r['Cohort']]['Wanted'])/int(r['Paired'])*100 for r in co],9.4)
box(.035,.105,.46,.113,'#e6f5f2','#c5e6df');box(.509,.105,.456,.113,'#ede8f6','#ddd1ef')
txt(.05,.198,'Roadmap opportunity',12,TEAL,'bold');txt(.05,.171,'Rust: 5,839 paired respondents want it without reporting use.',10.5,INK,'bold')
txt(.05,.144,'Desired share 34.2% vs current 15.7%  ·  +18.5 percentage points.',9.5,MUTED)
txt(.05,.121,'Investigate training pilots, not a forecast of adoption.',9.3,MUTED)
txt(.524,.198,'Coverage matters',12,PURPLE,'bold');txt(.524,.171,'31,671 used-list respondents; 27,079 paired responses.',10.2,INK,'bold')
txt(.524,.144,'22,112 archive respondents outside the paired language base.',9.5,MUTED)
txt(.524,.121,'Multi-select shares are not additive across tools.',9.3,MUTED)
txt(.035,.077,'Source: Stack Overflow 2025 Developer Survey archive · ODbL 1.0 / DbCL 1.0 · Technology selections from paired answers only',10,MUTED)
txt(.035,.052,'Static analytical preview. Survey is self-selected; stated future interest is not actual adoption. Official methodology reports 49,009; archive contains 49,191 rows.',9,MUTED)
fig.savefig(ROOT/'preview.png',dpi=110,facecolor=BG)
