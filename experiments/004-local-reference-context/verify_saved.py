#!/usr/bin/env python3
"""Offline integrity/budget verification; no model/service calls."""
import json,re,subprocess,sys
from datetime import datetime
from run_pilot import ROOT,REPO,BASELINE,read,sha,build,validate,check_request
RUN=ROOT/'execution/pilot-001'
def main():
 subprocess.run([sys.executable,str(ROOT/'prepare.py'),'--check'],check=True)
 for item in read(ROOT/'protocol-lock-v1.json')['files']:
  original=subprocess.check_output(['git','-C',str(REPO),'show',BASELINE+':'+str((ROOT/item['path']).relative_to(REPO))]);assert (ROOT/item['path']).read_bytes()==original
 for item in read(ROOT/'execution/runner-lock-v1.json')['files']:assert sha((ROOT/item['path']).read_bytes())==item['sha256'],item['path']
 data=build();summary=read(RUN/'summary.json');items=data['request_manifest'];rows=summary['results'];order=[i['condition'] for i in items]
 assert len(rows)<=12 and [r['condition'] for r in rows]==order[:len(rows)]
 assert [r['condition'] for r in summary['unexecuted']]==order[len(rows):]
 assert summary['wall_seconds']<=1200,summary['wall_seconds']
 assert read(RUN/'container-after.json')['Running'] is False,'Ollama still running'
 assert read(RUN/'service-stop.json')['exit_code']==0,'Ollama stop failed'
 integrity=read(RUN/'integrity-before.json');assert integrity['annotation_sha256']==sha((ROOT/'manual/agent-preliminary-v1.json').read_bytes())
 previous=datetime.fromisoformat(summary['started_at']);prompt=0;generated=0;metrics_missing=0
 for n,row in enumerate(rows,1):
  name=row['condition'];directory=RUN/row['directory'];meta=read(directory/'metadata.json');item=items[n-1];window=data['windows'][name]
  assert meta['ordinal']==n and meta['inference_attempts']==1
  assert datetime.fromisoformat(meta['started_at'])>=previous;previous=datetime.fromisoformat(meta['ended_at'])
  assert row['wall_seconds']<=180.1,'Hard timeout/capture overhead exceeded'
  request=read(directory/'request.body');check_request(request,data['settings'])
  assert (directory/'request.body').read_bytes()==(ROOT/item['path']).read_bytes()
  assert sha((directory/'request.body').read_bytes())==meta['request_sha256']==item['request_sha256']
  assert sha((directory/'response.body').read_bytes())==meta['response_sha256']
  assert (directory/'window.json').read_bytes()==(ROOT/'prepared/windows'/(name+'.json')).read_bytes()
  assert (directory/'source-window.txt').read_bytes()==window['text'].encode()
  if (directory/'reading.json').exists():
   expected=validate(read(directory/'reading.json'),request,window,data['texts'][window['document_id']]);saved=read(directory/'validation.json')
   for key in ['json_valid','schema_valid','reference_matches','id_count','visible_id_count','restored_fragments']:assert expected[key]==saved[key],(name,key)
   assert expected['restored_fragments']==read(directory/'restored-fragments.json')
   for error in expected['errors']:assert error in saved['errors']
  if row['input_tokens'] is not None:prompt+=row['input_tokens'];assert row['input_tokens']+1536<=8192
  if row['output_tokens'] is not None:generated+=row['output_tokens'];assert row['output_tokens']<=1536
  if row['input_tokens'] is None or row['output_tokens'] is None:metrics_missing+=1
  psfile=RUN/f'{n:02}-runtime-ps.json'
  if psfile.exists():
   for model in read(psfile)['models']:assert model['size_vram']==0 and model['digest']==data['settings']['expected_digest']
 assert generated<=18432 and prompt<=75072 and prompt+generated<=93504
 log=(RUN/'server.log').read_text();chats=[line for line in log.splitlines() if 'POST' in line and '"/api/chat"' in line]
 assert len(chats)<=len(rows),'Unexpected extra inference requests'
 if all((RUN/r['directory']/'metadata.json').exists() and read(RUN/r['directory']/'metadata.json').get('http_status')==200 for r in rows):assert len(chats)==len(rows)
 assert not re.search(r'truncated\s*=\s*[1-9]',log) and 'truncating input prompt' not in log.lower()
 print(json.dumps(dict(verified=True,attempted=len(rows),unexecuted=len(summary['unexecuted']),server_chat_requests=len(chats),wall_seconds=summary['wall_seconds'],known_input_tokens=prompt,known_output_tokens=generated,missing_metrics=metrics_missing,ollama_running=False,semantic_correctness='not asserted; agent review separate'),indent=2))
if __name__=='__main__':main()
