"""Known answers, reorder invariances and deliberate result corruptions."""
import copy,hashlib,importlib.util,json,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('independent',ROOT/'code/check_study.py');check=importlib.util.module_from_spec(spec);spec.loader.exec_module(check)
raw=json.loads((ROOT/'results/study.json').read_text());inputs=json.loads((ROOT/'study/inputs.json').read_text());known=[]
cases=raw['families'][0]['cases']
assert cases[0]['policies']['value_sensitive']['evaluated_nodes']==['profile_A'];known.append('Harmless title whitespace stops at unchanged profile')
assert cases[4]['policies']['complete']['evaluated_nodes']==[] and cases[4]['policies']['value_sensitive']['evaluated_nodes']==[];known.append('Unrelated root causes no dependent recheck')
assert cases[5]['policies']['value_sensitive']['evaluated_nodes']==['keys_B','view_B'];known.append('Row reorder changes root but canonical key/view values stay equal')
a=cases[2]['reference']['answer_A'];assert a['totals']==[{'year':2026,'borough':'East','total':31},{'year':2026,'borough':'West','total':26}];known.append('Context-year correction moves exact31/26totals to2026')
assert cases[3]['reference']['answer_A']['status']=='abstain' and cases[3]['reference']['answer_all']['status']=='partial';known.append('Entity mismatch abstains for A and makes combined answer partial')
assert cases[7]['reference']['answer_B']['status']=='partial' and cases[8]['reference']['answer_B']['status']=='complete';assert sum(r['total'] for r in cases[8]['reference']['answer_B']['totals'])==90;known.append('Key normalization repair restores B total90')
assert cases[11]['reference']['answer_A']['missing_ids']==[{'branch':'A','raw_id':'S99'}] and cases[11]['reference']['answer_A']['status']=='partial';assert sum(r['total'] for r in cases[11]['reference']['answer_A']['totals'])==43;known.append('Absent key explicitly partial; known matched total43')
assert cases[11]['changed_roots']==['attendance_A','title_A'];known.append('Multi-root revision lists both changed roots')
invariances=0
for family in inputs['families']:
 for roots in [family['initial']]+[r['roots'] for r in family['revisions']]:
  baseline=check.full(roots);changed=copy.deepcopy(roots)
  for name in ['attendance_A','attendance_B','schools']:changed[name].reverse()
  other=check.full(changed);assert all(baseline[n]==other[n] for n in check.ORDER);invariances+=1
mutants=[]
def total(x):x['families'][0]['cases'][0]['policies']['full']['after']['answer_A']['totals'][0]['total']+=1
def edge(x):x['graph']['construction_guidance']['view_A']=[]
def version(x):x['families'][0]['cases'][0]['policies']['complete']['source_versions']['title_A']='0'*64
def row(x):x['families'][0]['cases'][0]['policies']['full']['after']['view_A']['rows'][0]['value']+=1
def count(x):x['families'][0]['cases'][0]['policies']['full']['evaluation_count']+=1
def omitted(x):x['families'][0]['cases'][2]['policies']['complete']['evaluated_nodes'].remove('view_A')
for name,mutate in [('answer_total',total),('guidance_edge',edge),('root_version',version),('view_row',row),('evaluation_count',count),('required_recheck',omitted)]:
 bad=copy.deepcopy(raw);mutate(bad)
 try:check.check(bad)
 except AssertionError as e:mutants.append({'name':name,'caught':True,'reason':str(e)})
 else:raise AssertionError('Mutation escaped: '+name)
before=hashlib.sha256((ROOT/'results/study.json').read_bytes()).hexdigest();subprocess.run(['python3','code/run_study.py'],cwd=ROOT,stdout=subprocess.DEVNULL,check=True);after=hashlib.sha256((ROOT/'results/study.json').read_bytes()).hexdigest();assert before==after
report={'status':'passed','known_answers':known,'joint_row_reorder_invariances':invariances,'corruptions':mutants,'byte_identical_replay':True,'raw_sha256':after};(ROOT/'results/controls-validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
