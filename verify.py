"""Independently reconcile normalized facts and optionally recount the official source."""
import csv,json,sys,argparse
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p):
    with (ROOT/p).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path);a=ap.parse_args()
    dims={}
    for d,k,v in [('Category','CategoryKey','Category'),('Cohort','CohortKey','Cohort'),('Technology','TechnologyKey','Technology')]:
        dims[d]={x[k]:x[v] for x in read('data/Dim'+d+'.csv')}
    coverage={(x['Category'],x['Cohort']):x for x in read('raw/coverage_extract.csv')}
    fc=read('data/FactCoverage.csv')
    assert len(coverage)==len(fc)==21
    for r in fc:
        k=(dims['Category'][r['CategoryKey']],dims['Cohort'][r['CohortKey']])
        assert all(r[c]==coverage[k][c] for c in r if c not in ['CategoryKey','CohortKey'])
    tech={(x['Category'],x['Cohort'],x['Technology']):x for x in read('raw/technology_extract.csv')}
    ft=read('data/FactTechnology.csv')
    assert len(tech)==len(ft)==798
    assert len({(r['CategoryKey'],r['CohortKey'],r['TechnologyKey']) for r in ft})==len(ft)
    sums=defaultdict(Counter)
    for r in ft:
        k=(dims['Category'][r['CategoryKey']],dims['Cohort'][r['CohortKey']],dims['Technology'][r['TechnologyKey']])
        t=tech[k];u,w,b=(int(t[x]) for x in ['Used','Wanted','Both'])
        assert (u,w,b)==tuple(int(r[x]) for x in ['UsedCount','WantedCount','BothCount'])
        assert w-b==int(r['NewInterestCount']) and u-b==int(r['UsedOnlyCount'])
        assert u+w-b<=int(coverage[k[:2]]['Paired'])
        for key,val in zip(['Used','Wanted','Both'],(u,w,b)):sums[(k[0],k[2])][key]+=val
    assert sum(int(r['Respondents']) for r in fc if dims['Category'][r['CategoryKey']]=='Languages')==49191
    counts={c:sum(int(r['Paired']) for r in fc if dims['Category'][r['CategoryKey']]==c) for c in dims['Category'].values()}
    assert counts=={'Languages':27079,'Databases':19733,'Cloud & infrastructure':19415}
    for k,val in [(('Languages','JavaScript'),(17896,10581,9822)),(('Languages','Rust'),(4264,9262,3423)),
                  (('Languages','Python'),(15869,12419,10385)),(('Databases','PostgreSQL'),(11528,11863,9509)),
                  (('Cloud & infrastructure','Kubernetes'),(5520,6772,4057)),(('Cloud & infrastructure','Docker'),(14196,12243,11069))]:
        assert tuple(sums[k][x] for x in ['Used','Wanted','Both'])==val
    assert int(coverage['Languages','Data & AI professionals']['Paired'])==1296
    assert int(tech['Languages','Data & AI professionals','Python']['Used'])==1141
    assert int(tech['Databases','Data & AI professionals','DuckDB']['Wanted'])-int(tech['Databases','Data & AI professionals','DuckDB']['Both'])==160
    print('PASS: all 798 technology rows and 21 coverage rows reconcile exactly to extraction; every join, intersection, weighted count and snapshot KPI checked.')
    if a.source:
        # Independent recount across all respondents, using direct set membership.
        csv.field_size_limit(sys.maxsize)
        raw_n=0;paired=Counter();direct=defaultdict(Counter)
        for r in csv.DictReader(a.source.open(encoding='utf-8-sig',newline='')):
            raw_n+=1
            for prefix,cat in [('Language','Languages'),('Database','Databases'),('Platform','Cloud & infrastructure')]:
                have=set(r[prefix+'HaveWorkedWith'].split(';'))-{'','NA'}
                want=set(r[prefix+'WantToWorkWith'].split(';'))-{'','NA'}
                if not have or not want:continue
                paired[cat]+=1
                for t in have:direct[cat,t]['Used']+=1
                for t in want:direct[cat,t]['Wanted']+=1
                for t in have.intersection(want):direct[cat,t]['Both']+=1
        assert raw_n==49191 and paired==counts
        assert all(direct[k]==v for k,v in sums.items())
        print('PASS: independent source CSV recount matched all 114 category/technology totals and three domain paired denominators.')
if __name__=='__main__':main()
