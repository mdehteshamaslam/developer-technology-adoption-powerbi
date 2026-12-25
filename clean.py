"""Validate anonymous raw extracts; build Power BI star schema and functional HTML."""
from pathlib import Path
import csv,json,hashlib
from collections import defaultdict,Counter
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'raw';D=ROOT/'data';Q=ROOT/'quality'
COHORT_ORDER=['Data & AI professionals','Full-stack professionals','Back-end professionals','Front-end professionals','Platform & DevOps professionals','Other professional developers','Other respondents']
CAT_ORDER=['Languages','Databases','Cloud & infrastructure']
def read(path):
    with path.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def write(path,cols,rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(cols);w.writerows(rows)
def profile(rows,p):
    write(p,['Field','Rows','BlankOrNull','Distinct'],[[c,len(rows),sum(r[c] in ('',None) for r in rows),len({r[c] for r in rows if r[c] not in ('',None)})] for c in rows[0]])
def main():
    D.mkdir(exist_ok=True);Q.mkdir(exist_ok=True)
    p=json.loads((R/'provenance.json').read_text())
    for file,h in p['raw_aggregate_hashes'].items():assert hashlib.sha256((R/file).read_bytes()).hexdigest()==h
    cov=read(R/'coverage_extract.csv');toc=read(R/'technology_extract.csv')
    profile(cov,Q/'coverage_before_profile.csv');profile(toc,Q/'technology_before_profile.csv')
    covcols=['Respondents','HaveAnswered','WantAnswered','Paired','HaveOnly','WantOnly','Neither']
    techcols=['Used','Wanted','Both']
    def normal(rows,names):
        for r in rows:
            for k,v in r.items():
                v=v.strip()
                if not v:raise ValueError('Null in aggregate input: '+k)
                r[k]=int(v) if k in names else v
                if k in names:assert r[k]>=0
    normal(cov,covcols);normal(toc,techcols)
    cd={c:i+1 for i,c in enumerate(CAT_ORDER)};gd={g:i+1 for i,g in enumerate(COHORT_ORDER)}
    assert {r['Category'] for r in cov}==set(cd);assert {r['Cohort'] for r in cov}==set(gd)
    tech_keys=sorted({(r['Category'],r['Technology']) for r in toc},key=lambda x:(cd[x[0]],x[1].casefold()))
    td={k:i+1 for i,k in enumerate(tech_keys)}
    ck={(r['Category'],r['Cohort']):r for r in cov};assert len(ck)==len(cov)==len(cd)*len(gd)
    seen=set()
    for r in cov:
        assert r['Paired']+r['HaveOnly']+r['WantOnly']+r['Neither']==r['Respondents']
        assert r['HaveAnswered']==r['Paired']+r['HaveOnly'] and r['WantAnswered']==r['Paired']+r['WantOnly']
    for r in toc:
        k=(r['Category'],r['Cohort'],r['Technology'])
        assert k not in seen;seen.add(k)
        n=ck[k[:2]]['Paired'];u,w,b=(r[x] for x in techcols)
        assert 0<=b<=min(u,w) and u+w-b<=n and u<=n and w<=n
        r['NewInterest']=w-b;r['UsedOnly']=u-b
    assert len(toc)==len(td)*len(gd)
    for cat in cd:assert sum(r['Respondents'] for r in cov if r['Category']==cat)==p['source_rows']
    write(D/'DimCategory.csv',['CategoryKey','Category','CategorySort'],[(v,k,v) for k,v in cd.items()])
    write(D/'DimCohort.csv',['CohortKey','Cohort','CohortSort'],[(v,k,v) for k,v in gd.items()])
    write(D/'DimTechnology.csv',['TechnologyKey','Technology','CategoryLabel'],[(i,t,c) for (c,t),i in td.items()])
    write(D/'FactCoverage.csv',['CategoryKey','CohortKey',*covcols],[[cd[r['Category']],gd[r['Cohort']],*[r[k] for k in covcols]] for r in cov])
    write(D/'FactTechnology.csv',['CategoryKey','CohortKey','TechnologyKey','UsedCount','WantedCount','BothCount','NewInterestCount','UsedOnlyCount'],
          [[cd[r['Category']],gd[r['Cohort']],td[(r['Category'],r['Technology'])],*[r[k] for k in ['Used','Wanted','Both','NewInterest','UsedOnly']]] for r in toc])
    profile(read(D/'FactCoverage.csv'),Q/'coverage_after_profile.csv');profile(read(D/'FactTechnology.csv'),Q/'technology_after_profile.csv')
    totals={};tech_summ=[]
    for cat in cd:
        crows=[r for r in cov if r['Category']==cat]
        trows=[r for r in toc if r['Category']==cat]
        n=sum(r['Paired'] for r in crows);resp=sum(r['Respondents'] for r in crows)
        summed=defaultdict(Counter)
        for r in trows:
            for k in ['Used','Wanted','Both','NewInterest','UsedOnly']:summed[r['Technology']][k]+=r[k]
        ranked=[{'Technology':t,**cnt,'UsedRate':cnt['Used']/n,'WantedRate':cnt['Wanted']/n,'NewInterestRate':cnt['NewInterest']/n,'ContinuationRate':cnt['Both']/cnt['Used'] if cnt['Used'] else None,'GapPP':100*(cnt['Wanted']-cnt['Used'])/n} for t,cnt in summed.items()]
        for r in ranked:tech_summ.append({'Category':cat,**r})
        totals[cat]={'Respondents':resp,'Paired':n,'CoverageRate':n/resp,'HaveAnswered':sum(r['HaveAnswered'] for r in crows),'WantAnswered':sum(r['WantAnswered'] for r in crows),
          'Technologies':len(ranked),'TopUsed':max(ranked,key=lambda r:r['Used']),'TopWanted':max(ranked,key=lambda r:r['Wanted']),'TopNewInterest':max(ranked,key=lambda r:r['NewInterest'])}
    write(Q/'all_cohort_summary.csv',list(tech_summ[0]),[list(r.values()) for r in tech_summ])
    report={'source_rows':p['source_rows'],'source_duplicate_ids':p['duplicate_ids'],'source_exact_duplicates':p['exact_duplicate_rows'],'source_malformed_rows':p['malformed_rows'],
            'coverage_fact_rows':len(cov),'technology_fact_rows':len(toc),'distinct_category_technology_pairs':len(td),'duplicate_fact_keys':0,'null_aggregate_values':0,'orphan_keys':0,
            'source_status':p['category_validation'],'category_totals':totals}
    (Q/'quality_report.json').write_text(json.dumps(report,indent=2)+'\n')
    payload={'cats':CAT_ORDER,'cohorts':COHORT_ORDER,'coverage':cov,'tech':toc,'retrieved':p['retrieved_date_IST'],'archiveRows':p['source_rows']}
    template=(ROOT/'scripts/dashboard.template.html').read_text();assert template.count('__PAYLOAD__')==1
    (ROOT/'index.html').write_text(template.replace('__PAYLOAD__',json.dumps(payload,ensure_ascii=True,separators=(',',':')).replace('<','\\u003c')))
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
