#!/usr/bin/env python3
"""Offline view of saved Experiment 004 output; no semantic grading or inference."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
RUN=ROOT/'execution/pilot-001'
def encode(v):return (json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
def build_view():
 summary=json.loads((RUN/'summary.json').read_bytes());rows={r['condition']:r for r in summary['results']};missing={r['condition']:r for r in summary['unexecuted']}
 targets=json.loads((ROOT/'prepared/targets.json').read_bytes());manifest=json.loads((ROOT/'prepared/request-manifest.json').read_bytes());technical=dict(pilot_wall_seconds=summary['wall_seconds'],attempted=summary['attempted_requests'],unexecuted=summary['unexecuted'],requests=[])
 text='# Experiment 004 — full saved responses and restored source fragments\n\nTechnical view only. An existing/visible ID does not establish semantic support. Raw response.body, request.body, content.txt and metadata are preserved in each linked attempt directory.\n\n'
 text+='| Condition | Wall s | Input tokens | Output tokens | JSON/schema | Visible IDs | Errors |\n| --- | ---: | ---: | ---: | --- | ---: | ---: |\n'
 for entry in manifest:
  name=entry['condition'];r=rows.get(name)
  if r:
   text+=f"| {name} | {r['wall_seconds']:.3f} | {r['input_tokens']} | {r['output_tokens']} | {r['json_valid']}/{r['schema_valid']} | {r['visible_id_count']}/{r['id_count']} | {len(r['errors'])} |\n"
   technical['requests'].append(dict(**r,source_window_utf8_bytes=entry['source_window_utf8_bytes'],input_content_utf8_bytes=entry['input_content_utf8_bytes']))
  else:text+='| '+name+' | not executed | — | — | — | — | '+missing.get(name,{}).get('reason','unknown')+' |\n'
 for t in targets:
  text+='\n## '+t['id']+' — '+('diagnostic' if t['diagnostic'] else 'additional, mechanically selected')+'\n\n'
  for mode in 'ABC':
   name=t['id']+'/'+mode;r=rows.get(name);text+='### '+mode+'\n\n'
   if not r:text+='Not executed: '+missing.get(name,{}).get('reason','unknown')+'.\n\n';continue
   directory=RUN/r['directory'];prefix='pilot-001/'+r['directory']+'/'
   text+='[Full request]('+prefix+'request.body) · [Raw response]('+prefix+'response.body) · [Metadata]('+prefix+'metadata.json) · [Validation]('+prefix+'validation.json)\n\n'
   if (directory/'reading.json').exists():text+='Complete parsed model reading:\n\n~~~json\n'+json.dumps(json.loads((directory/'reading.json').read_bytes()),ensure_ascii=False,indent=2)+'\n~~~\n\n'
   elif (directory/'content.txt').exists():text+='Unparsed full content:\n\n~~~text\n'+(directory/'content.txt').read_text()+'\n~~~\n\n'
   else:text+='No model content returned. Inspect raw bytes and exception.\n\n'
   text+='Mechanical errors:\n\n~~~json\n'+json.dumps(r['errors'],ensure_ascii=False,indent=2)+'\n~~~\n\n'
   restored=json.loads((directory/'restored-fragments.json').read_bytes())
   if not restored:text+='No returned fragment was restored. This can be valid when no antecedent was proposed.\n\n'
   for f in restored:
    text+='Returned source ID '+f['id']+'; original span '+str(f['span'])+'; whitespace-only='+str(f['whitespace_only'])+'.\n\n~~~text\n'+f['text']+'\n~~~\n\n'
 technical['known_input_tokens']=sum(r['input_tokens'] or 0 for r in rows.values());technical['known_output_tokens']=sum(r['output_tokens'] or 0 for r in rows.values());technical['missing_token_metrics']=sum(r['input_tokens'] is None or r['output_tokens'] is None for r in rows.values())
 technical['model_verdicts']={}
 for t in targets:
  verdicts={}
  for mode in 'ABC':
   r=rows.get(t['id']+'/'+mode)
   if r and (RUN/r['directory']/'reading.json').exists():verdicts[mode]=json.loads((RUN/r['directory']/'reading.json').read_bytes())
   else:verdicts[mode]=None
  technical['model_verdicts'][t['id']]=dict(diagnostic=t['diagnostic'],conditions=verdicts)
 return technical,text.rstrip()+'\n'
if __name__=='__main__':
 technical,text=build_view()
 for path,data in [(ROOT/'execution/technical-summary.json',encode(technical)),(ROOT/'execution/FULL_RESPONSES.md',text.encode())]:
  if path.exists():assert path.read_bytes()==data,'Refusing to overwrite differing review'
  else:
   with path.open('xb') as out:out.write(data)
 print(json.dumps({k:v for k,v in technical.items() if k not in ['requests','model_verdicts']},ensure_ascii=False,indent=2))
