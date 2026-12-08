"""Execute an authored relational workflow and four cache maintenance policies."""
from pathlib import Path
import copy,hashlib,json,re,time,platform,sys
ROOT=Path(__file__).resolve().parents[1]
NODES=['profile_A','profile_B','keys_A','keys_B','relationship_A','relationship_B','view_A','view_B','answer_A','answer_B','answer_all']
POLICIES=['full','data_only','complete','value_sensitive']
DATA={};GUIDE={}
for b in 'AB':
 DATA['profile_'+b]=['title_'+b];GUIDE['profile_'+b]=[]
 DATA['keys_'+b]=['attendance_'+b];GUIDE['keys_'+b]=['type_'+b]
 DATA['relationship_'+b]=['keys_'+b,'schools'];GUIDE['relationship_'+b]=['type_'+b]
 DATA['view_'+b]=['attendance_'+b,'schools','keys_'+b,'relationship_'+b];GUIDE['view_'+b]=['profile_'+b]
 DATA['answer_'+b]=['view_'+b];GUIDE['answer_'+b]=[]
DATA['answer_all']=['view_A','view_B'];GUIDE['answer_all']=[]
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sha(x):return hashlib.sha256(canonical(x)).hexdigest()
def evaluate(node,cache):
 kind,b=node.rsplit('_',1)
 if kind=='profile':
  years=re.findall(r'\b20\d{2}\b',cache['title_'+b]);assert len(years)==1;return {'year':int(years[0])}
 if kind=='keys':
  normalizer=cache['type_'+b]['normalizer'];assert normalizer in ['identity','strip_hash']
  return sorted([{'raw':v,'normalized':v.lstrip('#') if normalizer=='strip_hash' else v} for v in {r['id'] for r in cache['attendance_'+b]}],key=lambda x:(x['raw'],x['normalized']))
 if kind=='relationship':
  ids={r['id'] for r in cache['schools']};keys=cache['keys_'+b]
  return {'supported':cache['type_'+b]['entity']=='school','normalizer':cache['type_'+b]['normalizer'],'matched_keys':sum(x['normalized'] in ids for x in keys),'unmatched_keys':sum(x['normalized'] not in ids for x in keys)}
 if kind=='view':
  rel=cache['relationship_'+b]
  if not rel['supported']:return {'status':'abstain','reason':'Entity type does not support a school join','rows':[],'missing_ids':[]}
  keys={x['raw']:x['normalized'] for x in cache['keys_'+b]};schools={r['id']:r['borough'] for r in cache['schools']};year=cache['profile_'+b]['year'];rows=[];missing=[]
  for r in cache['attendance_'+b]:
   norm=keys.get(r['id'])
   if norm in schools:rows.append({'year':year,'borough':schools[norm],'school':norm,'value':r['value']})
   else:missing.append(r['id'])
  return {'status':'partial' if missing else 'complete','reason':'Some keys have no school match' if missing else None,'rows':sorted(rows,key=lambda x:(x['year'],x['borough'],x['school'],x['value'])),'missing_ids':sorted(missing)}
 assert kind=='answer'
 branches='AB' if b=='all' else b;views=[cache['view_'+v] for v in branches];totals={};matched=0;missing=[]
 for branch,v in zip(branches,views):
  for r in v['rows']:
   key=(r['year'],r['borough']);totals[key]=totals.get(key,0)+r['value'];matched+=1
  missing.extend({'branch':branch,'raw_id':x} for x in v['missing_ids'])
 status='abstain' if all(v['status']=='abstain' for v in views) else 'complete' if all(v['status']=='complete' for v in views) else 'partial'
 return {'status':status,'totals':[{'year':key[0],'borough':key[1],'total':v} for key,v in sorted(totals.items())],'matched_rows':matched,'missing_ids':sorted(missing,key=lambda x:(x['branch'],x['raw_id'])),'abstained_branches':[v for v,out in zip(branches,views) if out['status']=='abstain']}
def parents(node):return DATA[node]+GUIDE[node]
def fresh(roots):
 c=copy.deepcopy(roots)
 for node in NODES:c[node]=evaluate(node,c)
 return c
def run():
 start=time.perf_counter();seal=json.loads((ROOT/'study/seal.json').read_text())
 for item in seal['files']:assert hashlib.sha256((ROOT/item['path']).read_bytes()).hexdigest()==item['sha256'],item['path']
 inputs=json.loads((ROOT/'study/inputs.json').read_text());output=[]
 for family in inputs['families']:
  initial=fresh(family['initial']);states={k:copy.deepcopy(initial) for k in POLICIES};ledgers={k:{n:{'last_evaluated_revision':0,'parent_semantic_hashes':{v:sha(initial[v]) for v in parents(n)},'output_sha256':sha(initial[n])} for n in NODES} for k in POLICIES};previous=family['initial'];cases=[]
  for revision in family['revisions']:
   step=revision['step'];roots=revision['roots'];changed=[r for r in roots if canonical(roots[r])!=canonical(previous[r])];reference=fresh(roots);receipts={}
   for policy in POLICIES:
    cache=states[policy];before={n:copy.deepcopy(cache[n]) for n in NODES};cache.update(copy.deepcopy(roots));active=set(changed);trace=[]
    for node in NODES:
     relevant=DATA[node] if policy=='data_only' else parents(node)
     triggered=policy=='full' or any(v in active for v in relevant)
     if not triggered:continue
     old=copy.deepcopy(cache[node]);new=evaluate(node,cache);cache[node]=new;changed_value=canonical(old)!=canonical(new)
     ledgers[policy][node]={'last_evaluated_revision':step,'parent_semantic_hashes':{v:sha(cache[v]) for v in parents(node)},'output_sha256':sha(new)}
     trace.append({'node':node,'trigger_parents':[v for v in relevant if v in active],'before_sha256':sha(old),'after_sha256':sha(new),'semantic_changed':changed_value})
     if policy!='value_sensitive' or changed_value:active.add(node)
    stale=[n for n in NODES if canonical(cache[n])!=canonical(reference[n])]
    mismatches=[{'node':n,'parent':v,'captured':h,'current':sha(cache[v])} for n,record in ledgers[policy].items() for v,h in record['parent_semantic_hashes'].items() if h!=sha(cache[v])]
    after={n:copy.deepcopy(cache[n]) for n in NODES}
    receipts[policy]={'evaluated_nodes':[x['node'] for x in trace],'evaluation_count':len(trace),'view_join_evaluations':sum(x['node'].startswith('view_') and cache[x['node']]['status']!='abstain' for x in trace),'unchanged_evaluations':sum(not x['semantic_changed'] for x in trace),'trace':trace,'before':before,'after':after,'stale_nodes':stale,'answer_equal':{n:canonical(cache[n])==canonical(reference[n]) for n in ['answer_A','answer_B','answer_all']},'dependency_fingerprint_mismatches':mismatches,'provenance':copy.deepcopy(ledgers[policy]),'source_versions':{r:sha(v) for r,v in roots.items()}}
   cases.append({'id':(family['id']-1)*12+step,'step':step,'label':revision['label'],'changed_roots':changed,'reference':{n:reference[n] for n in NODES},'source_versions':{r:sha(v) for r,v in roots.items()},'policies':receipts});previous=roots
  output.append({'id':family['id'],'initial_semantic_values':{n:initial[n] for n in NODES},'cases':cases})
 cases=[c for fam in output for c in fam['cases']];summary={}
 for policy in POLICIES:
  receipts=[c['policies'][policy] for c in cases]
  summary[policy]={'revision_evaluations':sum(r['evaluation_count'] for r in receipts),'initial_evaluations':len(NODES)*len(output),'answer_mismatches':sum(not z for r in receipts for z in r['answer_equal'].values()),'cases_with_wrong_answer':sum(not all(r['answer_equal'].values()) for r in receipts),'stale_node_occurrences':sum(len(r['stale_nodes']) for r in receipts),'dependency_fingerprint_mismatches':sum(len(r['dependency_fingerprint_mismatches']) for r in receipts),'view_join_evaluations':sum(r['view_join_evaluations'] for r in receipts),'unchanged_evaluations':sum(r['unchanged_evaluations'] for r in receipts)}
 raw={'schema':1,'origin':inputs['origin'],'protocol_sha256':hashlib.sha256((ROOT/'study/PROTOCOL.md').read_bytes()).hexdigest(),'inputs_sha256':hashlib.sha256((ROOT/'study/inputs.json').read_bytes()).hexdigest(),'graph':{'node_order':NODES,'direct_data':DATA,'construction_guidance':GUIDE},'families':output,'summary':summary,'denominators':{'families':6,'revision_cases':72,'policy_receipts':288,'answer_comparisons':864}}
 blob=canonical(raw)+b'\n';(ROOT/'results/study.json').write_bytes(blob)
 (ROOT/'analysis/primary-run.json').write_text(json.dumps({'seconds':time.perf_counter()-start,'python':sys.version,'platform':platform.platform(),'raw_bytes':len(blob),'raw_sha256':hashlib.sha256(blob).hexdigest(),'status':'primary computation complete; independent validation pending','summary':summary},indent=2)+'\n');print(json.dumps({'raw_bytes':len(blob),'raw_sha256':hashlib.sha256(blob).hexdigest(),'summary':summary},indent=2))
if __name__=='__main__':run()
