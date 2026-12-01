#!/usr/bin/env python3
"""Offline technical comparison of saved responses; no inference or semantic grading."""
import json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
RUN=ROOT/'execution/pilot-001'
def encoded(v): return (json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
def digest(v): return hashlib.sha256(v).hexdigest()
def build():
 summary=json.loads((RUN/'summary.json').read_bytes());lookup={r['request_id']:r for r in summary['results']}; rows=[]
 text='# Experiment 003 — saved-response review\n\nAutomatic technical view only. Semantic judgments belong to the separately labelled agent assessment and require human verification.\n\n'
 text+='| Request | Wall s | Input tokens | Output tokens | JSON | Schema | Exact citations | Claims with target evidence | Errors |\n| --- | ---: | ---: | ---: | --- | --- | --- | --- | ---: |\n'
 for r in summary['results']:
  text+=f"| {r['request_id']} | {r['wall_seconds']:.3f} | {r['input_tokens']} | {r['output_tokens']} | {r['json_valid']} | {r['schema_valid']} | {r['exact_citation_count']}/{r['citation_count']} | {r['claims_with_target_evidence']}/{r['claim_count']} | {len(r['errors'])} |\n"
 technical=dict(model_identity=json.loads((RUN/'runtime-before.json').read_bytes())['version'],pilot_wall_seconds=summary['wall_seconds'],by_condition={},repeatability={},context_cost={})
 for mode in 'ABC':
  selected=[r for r in summary['results'] if r['request_id'].startswith(mode+'/')]
  technical['by_condition'][mode]=dict(requests=len(selected),wall_seconds_sum=sum(r['wall_seconds'] for r in selected),known_input_tokens_sum=sum(r['input_tokens'] or 0 for r in selected),known_output_tokens_sum=sum(r['output_tokens'] or 0 for r in selected),missing_token_metrics=sum(r['input_tokens'] is None or r['output_tokens'] is None for r in selected),json_valid=sum(r['json_valid'] for r in selected),schema_valid=sum(r['schema_valid'] for r in selected),passed=sum(r['passed'] for r in selected))
 for target in ['T01','T02']:
  a,b,c=(lookup.get(mode+'/'+target) for mode in 'ABC')
  def load(row,filename):
   file=RUN/row['directory']/filename if row else None
   return file.read_bytes() if file and file.exists() else None
  aa,bb=load(a,'content.txt'),load(b,'content.txt');ac,bc=load(a,'claims.json'),load(b,'claims.json')
  technical['repeatability'][target]=dict(request_bytes_equal=load(a,'request.body')==load(b,'request.body'),response_content_bytes_equal=None if aa is None or bb is None else aa==bb,parsed_json_equal=None if ac is None or bc is None else json.loads(ac)==json.loads(bc),note='Repeatability, not truth or independent semantic confirmation.')
  context=json.loads((ROOT/f'prepared/context-{target}.json').read_bytes())
  ctx=dict(rendered_packet_utf8_bytes=context['rendered_utf8_bytes'],rendered_packet_characters=len(encoded(context['rendered']).decode()),selected_sources=[p['source_id'] for p in context['rendered']])
  if b and c:
   ctx['C_minus_B_wall_seconds']=c['wall_seconds']-b['wall_seconds']
   for key in ['input_tokens','output_tokens']:
    ctx['C_minus_B_'+key]=None if b[key] is None or c[key] is None else c[key]-b[key]
   for key in ['prompt_eval_duration','load_duration','eval_duration','total_duration']:
    bv=b['ollama_metrics'].get(key);cv=c['ollama_metrics'].get(key);ctx['C_minus_B_'+key+'_seconds']=None if bv is None or cv is None else (cv-bv)/1e9
  technical['context_cost'][target]=ctx
 for target in ['T01','T02']:
  text+='\n## '+target+'\n'
  for mode in 'ABC':
   row=lookup.get(mode+'/'+target)
   if not row: text+='\n### '+mode+' — not attempted\n';continue
   directory=RUN/row['directory'];text+='\n### '+mode+'\n\n'
   text+='Raw artifacts: '+str(directory.relative_to(ROOT))+'/.\n\n'
   text+='Errors:\n\n~~~json\n'+json.dumps(row['errors'],ensure_ascii=False,indent=2)+'\n~~~\n\n'
   if (directory/'claims.json').exists():
    payload=json.loads((directory/'claims.json').read_bytes())
    for i,claim in enumerate(payload.get('claims',[]),1):
     text+=f'Claim {mode}/{target}/C{i:02}:\n\n~~~json\n'+json.dumps(claim,ensure_ascii=False,indent=2)+'\n~~~\n\n'
   elif (directory/'content.txt').exists(): text+='Unparsed original content:\n\n~~~text\n'+(directory/'content.txt').read_text()+'\n~~~\n'
   else: text+='No model content was returned. Inspect raw response and exception.\n'
 return technical,text
if __name__=='__main__':
 technical,text=build()
 for file,content in [(ROOT/'execution/technical-comparison.json',encoded(technical)),(ROOT/'execution/REVIEW.md',text.encode())]:
  if file.exists(): assert file.read_bytes()==content,'Refusing to overwrite differing review: '+str(file)
  else:
   with file.open('xb') as out: out.write(content)
 print(json.dumps(technical,ensure_ascii=False,indent=2))
