#!/usr/bin/env python3
"""Offline human-readable artifact views. No inference or semantic decisions."""
import json
from core import ROOT

def read(path):return json.loads(path.read_bytes())
def write(path,text):
 content=(text.rstrip()+'\n').encode()
 if path.exists():assert path.read_bytes()==content,'View differs; retain old version'
 else:
  with path.open('xb') as f:f.write(content)
def main():
 run=ROOT/'run';summary=read(run/'summary.json');state=read(run/'registry-final.json');queue=read(run/'queue-selection.json');records={r['task_id']:r for r in read(run/'primary-records.json')+read(run/'followup-records.json')}
 text='# Full reader tasks and answers\n\nUnchanged source/question/content; IDs below are external bookkeeping, not included in the model messages.\n\n'
 text+='| Task | Seconds | Input tokens | Output tokens | Transport/termination errors |\n| --- | ---: | ---: | ---: | --- |\n'
 for row in summary['results']:text+=f"| {row['case']} | {row['wall_seconds']:.3f} | {row['input_tokens']} | {row['output_tokens']} | {len(row['errors'])} |\n"
 for row in summary['results']:
  identifier=row['case'];d=run/identifier;task=read(d/'task.json');answer=(d/'answer.txt').read_text() if (d/'answer.txt').exists() else '(No text returned; inspect error.)'
  text+='\n## '+identifier+'\n\nSource: '+task['document_id']+'; '+str(task['span'])+'.\n\n~~~text\n'+task['text']+'\n~~~\n\nQuestion: '+task['question']+'\n\nFull answer:\n\n~~~text\n'+answer+'\n~~~\n\n[Request](run/'+identifier+'/request.body) · [Raw envelope](run/'+identifier+'/response.body) · [Metrics/errors](run/'+identifier+'/metadata.json)\n'
 write(ROOT/'READINGS.md',text)
 trace='# Automatically selected followup traces\n\nMechanical routing, not validated semantic links. Every raw primary answer, gap reason, chosen source and followup is preserved. Agent judgments belong to REPORT.md, separately.\n\n'
 for selected in queue['selected']:
  issue=next(i for i in state['issues'] if i['id']==selected['issue_id']);trigger=issue['trigger_task'];task=selected['task'];original=read(run/trigger/'task.json')
  trace+='## '+issue['id']+' — '+selected['route']+'\n\nOriginal source fragment ('+issue['paragraph_id']+'):\n\n~~~text\n'+original['text']+'\n~~~\n\nPrimary question: '+original['question']+'\n\nFull primary answer:\n\n~~~text\n'+records[trigger]['answer']+'\n~~~\n\nRegistered gap: '+issue['type']+'. Reason: '+issue['reason']+'.\n\n'
  if selected['route']=='reference':
   trace+='Selected word: '+issue['word']+'; original mention span: '+str(issue['reference_span'])+'. Whole target sentence with up to one predecessor/follower; no cross-document text.\n\n'
  else:
   search=next(s for s in queue['searches'] if s['issue_id']==issue['id']);trace+='Literal label: '+issue['expression']+'. All ranked block candidates:\n\n'
   for n,hit in enumerate(search['ranked_candidates'],1):trace+=str(n)+'. '+hit['id']+'; '+hit['path']+'; exact occurrences='+str(len(hit['occurrences']))+'; start='+str(hit['span']['char_start'])+'.\n'
   trace+='\n'
  trace+='Chosen original source ('+task['document_id']+'):\n\n~~~text\n'+task['text']+'\n~~~\n\nFollowup question: '+task['question']+'\n\nFull answer:\n\n~~~text\n'+records[task['id']]['answer']+'\n~~~\n\nStored task: '+task['id']+'. Final status: '+issue['status']+'; semantic resolution accepted: false.\n\n'
 write(ROOT/'TRACE.md',trace)
 expressions='# Literal expression proposals\n\nThese are not canonical entities or confirmed actions. Source occurrence is mechanical; role/type/meaning remains unverified. Repeated labels are not merged.\n\n'
 for label,key in [('Mention proposals','mentions'),('Action-expression proposals','actions')]:
  expressions+='## '+label+'\n\n| Record | Task | Expression | Original character ranges |\n| --- | --- | --- | --- |\n'
  for item in state[key]:expressions+='| '+item['id']+' | '+item['task_id']+' | '+item['expression'].replace('|','\\|')+' | '+', '.join(str(s['char_start'])+':'+str(s['char_end']) for s in item['matches'])+' |\n'
 expressions+='\n## Unaligned responses\n\nNothing is silently fixed; full raw answers remain in READINGS.md.\n\n'
 for parsed in state['parses']:
  if parsed['unmatched']:expressions+='### '+parsed['task_id']+'\n\n~~~json\n'+json.dumps(parsed['unmatched'],ensure_ascii=False,indent=2)+'\n~~~\n\n'
 write(ROOT/'EXPRESSIONS.md',expressions)
 print('Saved full reading, trace and expression views; no model calls.')
if __name__=='__main__':main()
