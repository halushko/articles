#!/usr/bin/env python3
"""Offline replay of deterministic routing and integrity checks, never inference."""
import json,re
from core import ROOT,RULES,SETTINGS,encoded,sha,build_registry,choose_followups,make_request
from prepare_inputs import check

def main():
 c=check();run=ROOT/'run';summary=json.loads((run/'summary.json').read_bytes());records=json.loads((run/'primary-records.json').read_bytes());initial=build_registry(records,c)
 assert initial==json.loads((run/'registry-before-followups.json').read_bytes()),'Primary registry replay differs'
 selected=choose_followups(initial,c);queue=json.loads((run/'queue-selection.json').read_bytes());assert selected==queue['selected'] and initial['searches']==queue['searches'] and initial['eligible_queue']==queue['eligible']
 planned=c['primary']+[s['task'] for s in selected];by_id={t['id']:t for t in planned};assert len(summary['results'])<=24 and summary['wall_seconds']<=1200
 assert [r['case'] for r in summary['results']]==[r['task_id'] for r in records]+[r['task_id'] for r in json.loads((run/'followup-records.json').read_bytes())]
 payloads=set();prompt=output=0
 for result in summary['results']:
  identifier=result['case'];d=run/identifier;task=by_id[identifier];raw=(d/'request.body').read_bytes();assert raw==encoded(make_request(task));assert raw==(ROOT/'requests'/(identifier+'.json')).read_bytes()
  assert sha(raw) not in payloads;payloads.add(sha(raw));q=json.loads(raw);assert 'format' not in q and len(q['messages'])==2 and q['messages'][0]['content']==RULES['system']
  meta=json.loads((d/'metadata.json').read_bytes());body=(d/'response.body').read_bytes();assert meta['response_sha256']==sha(body);assert meta['request_sha256']==sha(raw);assert meta['inference_attempts']==1;assert result['wall_seconds']<=180.1
  doc=c['texts'][task['document_id']];s=task['span'];assert doc[s['char_start']:s['char_end']]==task['text'];assert doc.encode()[s['byte_start']:s['byte_end']]==task['text'].encode()
  if (d/'answer.txt').exists():assert json.loads(body)['message']['content'].encode()==(d/'answer.txt').read_bytes()
  if result['input_tokens'] is not None:prompt+=result['input_tokens'];assert result['input_tokens']+512<=8192
  if result['output_tokens'] is not None:output+=result['output_tokens'];assert result['output_tokens']<=512
 final=json.loads((run/'registry-final.json').read_bytes());assert all(not m['description_established'] and not m['verified_semantically'] for m in final['mentions']);assert all(not a['verified_semantically'] for a in final['actions'])
 for link in json.loads((run/'candidate-links.json').read_bytes()):assert not link['accepted']
 log=(run/'server.log').read_text();count=sum('POST' in line and '"/api/chat"' in line for line in log.splitlines());assert count==len(summary['results']);assert not re.search(r'truncated\s*=\s*[1-9]',log)
 assert json.loads((run/'container-after.json').read_bytes())['Running'] is False
 print(json.dumps(dict(verified=True,requests=count,primary=len(records),followups=len(selected),input_tokens=prompt,output_tokens=output,wall_seconds=summary['wall_seconds'],queue_reproduced_from_saved_answers=True,semantic_accuracy='not evaluated by code',ollama_running=False),indent=2))
if __name__=='__main__':main()
