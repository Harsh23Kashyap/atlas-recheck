"""Generate authored revision inputs only; do not evaluate the workflow."""
from pathlib import Path
import copy,hashlib,json,datetime
ROOT=Path(__file__).resolve().parents[1]
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
families=[]
for n in [4,8,16]:
 for mode in ['plain','prefixed-odd']:
  prefix=lambda i:('#' if mode=='prefixed-odd' and i%2 else '')+f'S{i:02}'
  roots={'attendance_A':[{'id':prefix(i),'value':10+i} for i in range(1,n+1)],'attendance_B':[{'id':prefix(i),'value':20+i} for i in range(1,n+1)],'schools':[{'id':f'S{i:02}','borough':'East' if i%2 else 'West'} for i in range(1,n+1)],'title_A':'Attendance 2024','title_B':'Attendance 2025','type_A':{'entity':'school','normalizer':'strip_hash' if mode=='prefixed-odd' else 'identity'},'type_B':{'entity':'school','normalizer':'strip_hash' if mode=='prefixed-odd' else 'identity'},'unrelated':{'note':'initial'}}
  initial=copy.deepcopy(roots);revisions=[]
  labels=['Harmless title whitespace','Attendance value correction','Context-year correction','Entity-type correction','Unrelated note edit','Row-order change','School borough correction','Key-format change','Normalizer correction','Second context-year correction','Entity-type restoration','Missing key and year correction']
  for step in range(1,13):
   if step==1:roots['title_A']+='  '
   if step==2:roots['attendance_A'][0]['value']+=7
   if step==3:roots['title_A']=roots['title_A'].replace('2024','2026')
   if step==4:roots['type_A']['entity']='building'
   if step==5:roots['unrelated']['note']='revised'
   if step==6:roots['attendance_B'].reverse()
   if step==7:roots['schools'][0]['borough']='West'
   if step==8:
    for row in roots['attendance_B']:row['id']='#'+row['id'].lstrip('#')
   if step==9:roots['type_B']['normalizer']='strip_hash'
   if step==10:roots['title_B']=roots['title_B'].replace('2025','2027')
   if step==11:roots['type_A']['entity']='school'
   if step==12:roots['attendance_A'][-1]['id']='S99';roots['title_A']=roots['title_A'].replace('2026','2028')
   revisions.append({'step':step,'label':labels[step-1],'roots':copy.deepcopy(roots)})
  families.append({'id':len(families)+1,'school_count':n,'id_format':mode,'initial':initial,'revisions':revisions})
inputs={'schema':1,'origin':'Authored invented school-attendance rows and cumulative revisions; no DAB or NYC observations.','families':families}
path=ROOT/'study/inputs.json';assert not path.exists(),'Do not replace prospective inputs';path.write_bytes(canonical(inputs)+b'\n')
seal={'sealed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'stage':'Before workflow evaluation, cache-policy simulation or outcome inspection','files':[{'path':str(f.relative_to(ROOT)),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()} for f in [ROOT/'study/PROTOCOL.md',path,Path(__file__).resolve()]]}
sealpath=ROOT/'study/seal.json';assert not sealpath.exists();sealpath.write_text(json.dumps(seal,indent=2)+'\n');print(json.dumps(seal,indent=2))
