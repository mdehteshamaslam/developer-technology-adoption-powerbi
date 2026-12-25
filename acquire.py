"""Verify Stack Overflow archive bytes; publish privacy-minimized aggregate extraction only."""
import argparse, csv, sys, json, hashlib, urllib.request, tempfile, shutil
from pathlib import Path
from collections import Counter, defaultdict
from datetime import date
ROOT=Path(__file__).resolve().parents[1]; RAW=ROOT/'raw'; QUALITY=ROOT/'quality'
BASE='https://media.githubusercontent.com/media/StackExchange/Survey/main/packages/archive/2025/'
POINTER='https://raw.githubusercontent.com/StackExchange/Survey/main/packages/archive/2025/'
CATEGORIES={'Language':'Languages','Database':'Databases','Platform':'Cloud & infrastructure'}
DATA_ROLES={'Data engineer','AI/ML engineer','Data scientist','Data or business analyst','Applied scientist','Database administrator or engineer','Developer, AI apps or physical AI'}
PLATFORM_ROLES={'DevOps engineer or professional','Cloud infrastructure engineer','System administrator'}
COHORTS=['Data & AI professionals','Full-stack professionals','Back-end professionals','Front-end professionals','Platform & DevOps professionals','Other professional developers','Other respondents']
SOURCE_COLS=['ResponseId','MainBranch','DevType']+[p+s for p in CATEGORIES for s in ['Choice','HaveWorkedWith','WantToWorkWith']]
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def download(url,p):
    with urllib.request.urlopen(url,timeout=180) as r, p.open('wb') as f:
        assert r.status==200
        shutil.copyfileobj(r,f)
def pointer(name):
    with urllib.request.urlopen(POINTER+name,timeout=30) as r:
        rows=r.read().decode().splitlines()
    return rows[1].split('sha256:')[1],int(rows[2].split()[1])
def write(path, cols, rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n'); w.writerow(cols);w.writerows(rows)
def missing(x):return x.strip() in ('','NA')
def split(x):
    if missing(x):return set(),0,0,0
    parts=x.split(';'); trimmed=[t.strip() for t in parts];valid=[t for t in trimmed if t and t!='NA']
    return set(valid),len(valid)-len(set(valid)),sum(a!=b for a,b in zip(parts,trimmed)),len(parts)-len(valid)
def classify(branch,role):
    if branch!='I am a developer by profession': return 'Other respondents'
    if role in DATA_ROLES:return 'Data & AI professionals'
    if role=='Developer, full-stack':return 'Full-stack professionals'
    if role=='Developer, back-end':return 'Back-end professionals'
    if role=='Developer, front-end':return 'Front-end professionals'
    if role in PLATFORM_ROLES:return 'Platform & DevOps professionals'
    return 'Other professional developers'
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--input',type=Path,help='Already downloaded official CSV (SHA still verified).')
    ap.add_argument('--retrieved',default=date.today().isoformat())
    args=ap.parse_args()
    RAW.mkdir(exist_ok=True);QUALITY.mkdir(exist_ok=True)
    expected,expected_size=pointer('results.csv')
    schema_hash,schema_size=pointer('schema.csv')
    schema=RAW/'source_schema.csv'
    if not schema.exists() or sha(schema)!=schema_hash:download(BASE+'schema.csv',schema)
    assert schema.stat().st_size==schema_size and sha(schema)==schema_hash
    csv.field_size_limit(sys.maxsize)
    ids=set(); row_hashes=set(); duplicate_id=exact_dups=missing_ids=bad_shape=0; all_n=0
    coverage=defaultdict(Counter); tech=defaultdict(Counter); catalog=defaultdict(set);role_counts=Counter()
    profile={c:{'missing':0,'whitespace':0,'distinct':set()} for c in SOURCE_COLS}
    qa=defaultdict(Counter)
    with tempfile.TemporaryDirectory() as temp:
        src=args.input if args.input else Path(temp)/'results.csv'
        if not args.input:download(BASE+'results.csv',src)
        assert src.stat().st_size==expected_size and sha(src)==expected, 'Official LFS SHA or size mismatch'
        with src.open(newline='',encoding='utf-8-sig') as f:
            reader=csv.DictReader(f)
            assert set(SOURCE_COLS).issubset(reader.fieldnames);source_width=len(reader.fieldnames)
            for row in reader:
                all_n+=1
                if None in row or any(row[c] is None for c in reader.fieldnames):bad_shape+=1;continue
                # Hash full row only in memory; no private source fields written.
                rh=hashlib.sha256(json.dumps(list(row.values()),ensure_ascii=False).encode()).digest()
                exact_dups+=rh in row_hashes;row_hashes.add(rh)
                rid=row['ResponseId'].strip()
                missing_ids+=not rid;duplicate_id+=rid in ids;ids.add(rid)
                for c in SOURCE_COLS:
                    x=row[c];profile[c]['missing']+=missing(x);profile[c]['whitespace']+=x!=x.strip()
                    if not missing(x):profile[c]['distinct'].add(x)
                cohort=classify(row['MainBranch'].strip(),row['DevType'].strip());role_counts[cohort]+=1
                for prefix,cat in CATEGORIES.items():
                    h,duph,trimh,emptyh=split(row[prefix+'HaveWorkedWith']);w,dupw,trimw,emptyw=split(row[prefix+'WantToWorkWith'])
                    q=qa[cat];q['duplicate_tokens_removed']+=duph+dupw;q['tokens_trimmed']+=trimh+trimw;q['empty_tokens_removed']+=emptyh+emptyw
                    q['want_only_rows']+=bool(w and not h)
                    q['choice_missing_with_selections']+=missing(row[prefix+'Choice']) and bool(h or w)
                    q['choice_no_with_selections']+=row[prefix+'Choice'].strip()=='No' and bool(h or w)
                    c=coverage[(cat,cohort)];c['Respondents']+=1;c['HaveAnswered']+=bool(h);c['WantAnswered']+=bool(w)
                    c['Paired']+=bool(h and w);c['HaveOnly']+=bool(h and not w);c['WantOnly']+=bool(w and not h);c['Neither']+=not(h or w)
                    catalog[cat]|=h|w
                    if h and w:
                        for t in h|w:
                            counts=tech[(cat,cohort,t)];counts['Used']+=t in h;counts['Wanted']+=t in w;counts['Both']+=t in h&w
        assert all_n==len(ids) and not (bad_shape or duplicate_id or missing_ids or exact_dups)
        # All categories and all cohort rows preserved, including explicit observed zero counts.
        write(RAW/'coverage_extract.csv',['Category','Cohort','Respondents','HaveAnswered','WantAnswered','Paired','HaveOnly','WantOnly','Neither'],
          [[cat,co,*[coverage[(cat,co)][k] for k in ['Respondents','HaveAnswered','WantAnswered','Paired','HaveOnly','WantOnly','Neither']]] for cat in CATEGORIES.values() for co in COHORTS])
        write(RAW/'technology_extract.csv',['Category','Cohort','Technology','Used','Wanted','Both'],
           [[cat,co,t,*[tech[(cat,co,t)][k] for k in ['Used','Wanted','Both']]] for cat in CATEGORIES.values() for co in COHORTS for t in sorted(catalog[cat],key=str.casefold)])
    write(QUALITY/'source_profile.csv',['Field','SourceRows','BlankOrNA','DistinctNonblank','LeadingTrailingWhitespace'],
      [[c,all_n,profile[c]['missing'],len(profile[c]['distinct']),profile[c]['whitespace']] for c in SOURCE_COLS])
    provenance={'publisher':'Stack Overflow / Stack Exchange, Annual Developer Survey 2025',
      'source_page':'https://survey.stackoverflow.co/2025/technology','methodology':'https://survey.stackoverflow.co/2025/methodology',
      'archive':'https://github.com/StackExchange/Survey/tree/main/packages/archive/2025','source_csv_url':BASE+'results.csv',
      'source_pointer_url':POINTER+'results.csv','source_schema_url':BASE+'schema.csv','schema_pointer_url':POINTER+'schema.csv',
      'retrieved_date_IST':args.retrieved,'source_sha256':expected,'source_bytes':expected_size,'source_schema_sha256':schema_hash,'source_schema_bytes':schema_size,
      'source_rows':all_n,'source_columns':source_width,'unique_response_ids':len(ids),'missing_ids':missing_ids,'duplicate_ids':duplicate_id,
      'exact_duplicate_rows':exact_dups,'malformed_rows':bad_shape,'cohort_counts':dict(role_counts),'category_validation':dict(qa),
      'raw_aggregate_hashes':{p.name:sha(p) for p in [RAW/'coverage_extract.csv',RAW/'technology_extract.csv']},
      'license':'ODbL 1.0 for data/database and DbCL 1.0 for individual contents. Attribution and share alike retained.',
      'license_urls':['https://opendatacommons.org/licenses/odbl/1-0/','https://opendatacommons.org/licenses/dbcl/1-0/'],
      'privacy':'The full 140 MB source is verified and analyzed locally and not redistributed (metadata/free text, compensation, demographics and identifiers are unnecessary). The published raw folder holds the official questionnaire schema, exact source hashes and two non-identifying aggregate extracts. No source respondent ID, individual response, free text or location is released.',
      'methodology_note':'The archived CSV has 49,191 unique rows; published methodology page describes 49,009 responses used on the site. This project uses the archived CSV scope and its independent paired-answer rules, not the published charts; discrepancy is not resolved.'}
    (RAW/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
    print('Verified official SHA and',all_n,'unique archive rows; categories:',{cat:sum(coverage[(cat,co)]['Paired'] for co in COHORTS) for cat in CATEGORIES.values()})
if __name__=='__main__':main()
