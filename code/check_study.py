"""Independent SQLite reconstruction of the workflow and saved policy receipts."""
import copy,hashlib,json,pathlib,sqlite3,sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
ORDER=['profile_A','profile_B','keys_A','keys_B','relationship_A','relationship_B','view_A','view_B','answer_A','answer_B','answer_all']
D={};G={}
for b in 'AB':
 D['profile_'+b]=['title_'+b];G['profile_'+b]=[]
 D['keys_'+b]=['attendance_'+b];G['keys_'+b]=['type_'+b]
 D['relationship_'+b]=['keys_'+b,'schools'];G['relationship_'+b]=['type_'+b]
 D['view_'+b]=['attendance_'+b,'schools','keys_'+b,'relationship_'+b];G['view_'+b]=['profile_'+b]
 D['answer_'+b]=['view_'+b];G['answer_'+b]=[]
D['answer_all']=['view_A','view_B'];G['answer_all']=[]
def encode(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def digest(x):return hashlib.sha256(encode(x)).hexdigest()
def sql_node(node,cache):
 kind,branch=node.rsplit('_',1)
 if kind=='profile':return {'year':int(cache['title_'+branch].split()[-1])}
 db=sqlite3.connect(':memory:');db.row_factory=sqlite3.Row
 try:
  if kind=='keys':
   db.execute('create table source(id text)');db.executemany('insert into source values (?)',[(r['id'],) for r in cache['attendance_'+branch]])
   rule="ltrim(id,'#')" if cache['type_'+branch]['normalizer']=='strip_hash' else 'id'
   return [dict(r) for r in db.execute(f'SELECT DISTINCT id AS raw,{rule} AS normalized FROM source ORDER BY raw,normalized')]
  if kind=='relationship':
   db.execute('create table keys(raw text,normalized text)');db.executemany('insert into keys values (?,?)',[(r['raw'],r['normalized']) for r in cache['keys_'+branch]])
   db.execute('create table schools(id text)');db.executemany('insert into schools values (?)',[(r['id'],) for r in cache['schools']]);matched=db.execute('select count(*) from keys where exists(select 1 from schools where schools.id=keys.normalized)').fetchone()[0]
   return {'supported':cache['type_'+branch]['entity']=='school','normalizer':cache['type_'+branch]['normalizer'],'matched_keys':matched,'unmatched_keys':len(cache['keys_'+branch])-matched}
  if kind=='view':
   if not cache['relationship_'+branch]['supported']:return {'status':'abstain','reason':'Entity type does not support a school join','rows':[],'missing_ids':[]}
   db.execute('create table attendance(id text,value integer)');db.executemany('insert into attendance values (?,?)',[(r['id'],r['value']) for r in cache['attendance_'+branch]])
   db.execute('create table keys(raw text,normalized text)');db.executemany('insert into keys values (?,?)',[(r['raw'],r['normalized']) for r in cache['keys_'+branch]])
   db.execute('create table schools(id text,borough text)');db.executemany('insert into schools values (?,?)',[(r['id'],r['borough']) for r in cache['schools']])
   rows=[dict(r) for r in db.execute('select ? as year,s.borough,k.normalized as school,a.value from attendance a join keys k on k.raw=a.id join schools s on s.id=k.normalized order by year,borough,school,value',(cache['profile_'+branch]['year'],))]
   missing=[r[0] for r in db.execute('select a.id from attendance a left join keys k on k.raw=a.id left join schools s on s.id=k.normalized where s.id is null order by a.id')]
   return {'status':'partial' if missing else 'complete','reason':'Some keys have no school match' if missing else None,'rows':rows,'missing_ids':missing}
  assert kind=='answer';branches=['A','B'] if branch=='all' else [branch];views=[cache['view_'+b] for b in branches]
  db.execute('create table combined(year integer,borough text,school text,value integer)')
  for v in views:db.executemany('insert into combined values (?,?,?,?)',[(r['year'],r['borough'],r['school'],r['value']) for r in v['rows']])
  totals=[dict(r) for r in db.execute('select year,borough,sum(value) as total from combined group by year,borough order by year,borough')];count=db.execute('select count(*) from combined').fetchone()[0]
  statuses=[v['status'] for v in views];status='complete' if set(statuses)=={'complete'} else 'abstain' if set(statuses)=={'abstain'} else 'partial'
  missing=sorted([{'branch':b,'raw_id':x} for b,v in zip(branches,views) for x in v['missing_ids']],key=lambda x:(x['branch'],x['raw_id']))
  return {'status':status,'totals':totals,'matched_rows':count,'missing_ids':missing,'abstained_branches':[b for b,v in zip(branches,views) if v['status']=='abstain']}
 finally:db.close()
def full(roots):
 c=copy.deepcopy(roots)
 for n in ORDER:c[n]=sql_node(n,c)
 return c
def descendants(changed,roots,guidance):
 ids=list(roots)+ORDER;index={n:i for i,n in enumerate(ids)};n=len(ids);reach=[[False]*n for _ in ids]
 for child in ORDER:
  for parent in D[child]+(G[child] if guidance else []):reach[index[parent]][index[child]]=True
 for k in range(n):
  for i in range(n):
   if reach[i][k]:
    for j in range(n):reach[i][j]=reach[i][j] or reach[k][j]
 return {name for name in ORDER if any(reach[index[r]][index[name]] for r in changed)}
def check(raw):
 assert raw['graph']=={'node_order':ORDER,'direct_data':D,'construction_guidance':G},'declared graph changed'
 seal=json.loads((ROOT/'study/seal.json').read_text())
 for record in seal['files']:assert hashlib.sha256((ROOT/record['path']).read_bytes()).hexdigest()==record['sha256'],'sealed source bytes'
 assert raw['protocol_sha256']==hashlib.sha256((ROOT/'study/PROTOCOL.md').read_bytes()).hexdigest()
 assert len(raw['families'])==6 and all(len(f['cases'])==12 for f in raw['families'])
 inputs=json.loads((ROOT/'study/inputs.json').read_text());assert raw['inputs_sha256']==hashlib.sha256((ROOT/'study/inputs.json').read_bytes()).hexdigest()
 node_checks=0;answer_checks=0;receipts=0
 for family,saved in zip(inputs['families'],raw['families']):
  assert family['id']==saved['id'];initial=full(family['initial']);assert {n:initial[n] for n in ORDER}==saved['initial_semantic_values'];states={p:copy.deepcopy(initial) for p in ['full','data_only','complete','value_sensitive']};epochs={p:{n:0 for n in ORDER} for p in states};captured={p:{n:{v:digest(initial[v]) for v in D[n]+G[n]} for n in ORDER} for p in states};previous=family['initial']
  for revision,case in zip(family['revisions'],saved['cases']):
   roots=revision['roots'];step=revision['step'];reference=full(roots);changed=[r for r in roots if encode(roots[r])!=encode(previous[r])];assert case['changed_roots']==changed;assert case['reference']=={n:reference[n] for n in ORDER};versions={r:digest(v) for r,v in roots.items()};assert versions==case['source_versions'],'root version hash'
   for policy,rec in case['policies'].items():
    c=states[policy];assert rec['before']=={n:c[n] for n in ORDER};c.update(copy.deepcopy(roots));planned=set(ORDER) if policy=='full' else descendants(changed,roots,policy!='data_only');active=set(changed);evaluated=[];unchanged=0;joins=0;trace=[]
    for node in ORDER:
     trigger=any(p in active for p in D[node]+G[node]) if policy=='value_sensitive' else node in planned
     if not trigger:continue
     old=copy.deepcopy(c[node]);new=sql_node(node,c);c[node]=new;diff=encode(old)!=encode(new);evaluated.append(node);unchanged+=not diff;joins+=node.startswith('view_') and new['status']!='abstain';epochs[policy][node]=step;captured[policy][node]={v:digest(c[v]) for v in D[node]+G[node]}
     edges=D[node] if policy=='data_only' else D[node]+G[node]
     trace.append({'node':node,'trigger_parents':[v for v in edges if v in active],'before_sha256':digest(old),'after_sha256':digest(new),'semantic_changed':diff})
     if policy!='value_sensitive' or diff:active.add(node)
    assert rec['evaluated_nodes']==evaluated,'required recheck sequence'
    assert rec['evaluation_count']==len(evaluated),'evaluation count'
    assert rec['trace']==trace,'step trace'
    assert rec['unchanged_evaluations']==unchanged
    assert rec['view_join_evaluations']==joins, f'view join count: case{case["id"]}/{policy}: expected{joins}, got{rec["view_join_evaluations"]}'
    assert rec['after']=={n:c[n] for n in ORDER},'cached semantic values'
    stale=[n for n in ORDER if encode(c[n])!=encode(reference[n])];assert rec['stale_nodes']==stale,'stale-node list'
    ans={n:c[n]==reference[n] for n in ['answer_A','answer_B','answer_all']};assert rec['answer_equal']==ans,'answer equality flags'
    mismatch=[{'node':n,'parent':v,'captured':h,'current':digest(c[v])} for n in ORDER for v,h in captured[policy][n].items() if h!=digest(c[v])]
    assert sorted(rec['dependency_fingerprint_mismatches'],key=lambda x:(x['node'],x['parent']))==sorted(mismatch,key=lambda x:(x['node'],x['parent']))
    assert rec['source_versions']==versions,'policy root-version audit'
    for n in ORDER:assert rec['provenance'][n]=={'last_evaluated_revision':epochs[policy][n],'parent_semantic_hashes':captured[policy][n],'output_sha256':digest(c[n])},'node provenance'
    receipts+=1;node_checks+=len(ORDER);answer_checks+=3
   previous=roots
 for policy in ['full','data_only','complete','value_sensitive']:
  rr=[c['policies'][policy] for fam in raw['families'] for c in fam['cases']]
  expected={'revision_evaluations':sum(r['evaluation_count'] for r in rr),'initial_evaluations':66,'answer_mismatches':sum(not b for r in rr for b in r['answer_equal'].values()),'cases_with_wrong_answer':sum(not all(r['answer_equal'].values()) for r in rr),'stale_node_occurrences':sum(len(r['stale_nodes']) for r in rr),'dependency_fingerprint_mismatches':sum(len(r['dependency_fingerprint_mismatches']) for r in rr),'view_join_evaluations':sum(r['view_join_evaluations'] for r in rr),'unchanged_evaluations':sum(r['unchanged_evaluations'] for r in rr)}
  assert raw['summary'][policy]==expected,'summary counters'
 assert raw['denominators']=={'families':6,'revision_cases':72,'policy_receipts':288,'answer_comparisons':864}
 assert receipts==288 and answer_checks==864
 return {'maintenance_receipts':receipts,'cached_node_values':node_checks,'answer_comparisons':answer_checks,'independent_engine':'SQLite joins, grouping, distinct keys; Boolean transitive closure; independent cache state and provenance reconstruction'}
if __name__=='__main__':
 raw=json.loads((ROOT/'results/study.json').read_text())
 try:result=check(raw)
 except Exception as e:
  (ROOT/'analysis/first-check-failure.json').write_text(json.dumps({'raw_sha256':hashlib.sha256((ROOT/'results/study.json').read_bytes()).hexdigest(),'error':type(e).__name__+': '+str(e)},indent=2)+'\n');raise
 (ROOT/'results/validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
