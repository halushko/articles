#!/usr/bin/env python3
"""Exactly one bounded plain-text diagnostic; refuses to overwrite its run."""
import hashlib,json,re,signal,subprocess,time,traceback
from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,urlopen
from urllib.error import HTTPError
P=Path(__file__).resolve().parent
REPO=P.parent.parent
CONTAINER='scopus-2026-qwen25-reader'
BASE='http://127.0.0.1:11435'
SYSTEM='Answer the question using only the supplied text. If the text does not determine the answer, say so. Keep the answer brief.'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def save(p,v):
 with p.open('xb') as f:f.write((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode())
def now():return datetime.now(timezone.utc).isoformat()
def docker(args,timeout=15):
 r=subprocess.run(['docker']+args,capture_output=True,text=True,timeout=timeout)
 if r.returncode:raise RuntimeError(r.stderr)
 return dict(command=['docker']+args,exit_code=r.returncode,stdout=r.stdout,stderr=r.stderr)
def meta(path,body=None):
 with urlopen(Request(BASE+path,data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json'}),timeout=10) as r:return json.load(r)
def preflight():
 for item in read(P/'inputs.lock.json')['files']:assert sha((P/item['path']).read_bytes())==item['sha256'],item['path']
 settings=read(P/'settings.json');old=read(REPO/'experiments/004-local-reference-context/protocol/settings-v1.json');opts={**old['options'],'num_predict':512};assert settings['options']==opts
 for key in ['model','expected_digest','expected_ollama_version','think','stream','keep_alive','timeout_seconds']:assert settings[key]==old[key],key
 items=read(P/'request-manifest.json');assert len(items)==4
 for item in items:
  case=item['case'];q=read(P/item['request_path']);assert sha((P/item['request_path']).read_bytes())==item['sha256'];assert 'format' not in q
  source=read(P/'requests'/(case+'-source.json'));text=(P/'requests'/(case+'-text.txt')).read_bytes();original=(REPO/source['source_path']).read_bytes();s=source['span'];assert sha(original)==source['source_sha256'];assert original[s['byte_start']:s['byte_end']]==text
  assert original.decode()[s['char_start']:s['char_end']].encode()==text
  assert q['messages']==[dict(role='system',content=SYSTEM),dict(role='user',content=text.decode()+'\n\n'+source['question'])]
  assert q['model']==settings['model'] and q['options']==opts
  for key in ['stream','think','keep_alive']:assert q[key]==settings[key]
 return settings,items

def capture(run,item,settings,deadline):
 case=item['case'];d=run/case;d.mkdir();raw=(P/item['request_path']).read_bytes();assert sha(raw)==item['sha256'];(d/'request.body').write_bytes(raw)
 (d/'source-text.txt').write_bytes((P/'requests'/(case+'-text.txt')).read_bytes());(d/'source.json').write_bytes((P/'requests'/(case+'-source.json')).read_bytes())
 started=time.monotonic();timeout=min(180,deadline-started-10);info=dict(case=case,started_at=now(),endpoint=BASE+'/api/chat',request_sha256=sha(raw),timeout_seconds=timeout,inference_attempts=1,model=settings['model'],digest=settings['expected_digest'],ollama_version=settings['expected_ollama_version'],options=settings['options']);save(d/'started.json',info)
 print(json.dumps(dict(state='started',case=case,at=info['started_at'])),flush=True)
 response=None;envelope=None;errors=[];fatal=False;transport=False
 def expire(*_):raise TimeoutError('Hard request wall timeout')
 previous=signal.signal(signal.SIGALRM,expire);signal.setitimer(signal.ITIMER_REAL,max(.001,timeout))
 try:
  with (d/'response.body').open('xb') as f:
   try:response=urlopen(Request(BASE+'/api/chat',data=raw,headers={'Content-Type':'application/json'},method='POST'),timeout=max(.001,timeout))
   except HTTPError as e:response=e
   info.update(http_status=response.status,response_headers=dict(response.headers))
   while True:
    chunk=response.read(65536)
    if not chunk:break
    f.write(chunk);f.flush()
  if response.status!=200:errors.append(dict(kind='http',status=response.status))
  envelope=json.loads((d/'response.body').read_bytes());save(d/'response.json',envelope)
  if envelope.get('model')!=settings['model']:errors.append(dict(kind='model_mismatch'));fatal=True
  if not envelope.get('done') or envelope.get('done_reason')!='stop':errors.append(dict(kind='termination',reason=envelope.get('done_reason')))
  content=envelope.get('message',{}).get('content')
  if not isinstance(content,str):raise ValueError('Missing text content')
  (d/'answer.txt').write_bytes(content.encode())
 except Exception as e:
  errors.append(dict(kind='transport_or_response',message=repr(e)));transport=True;(d/'exception.txt').write_text(traceback.format_exc())
 finally:
  signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,previous)
  if response is not None:response.close()
 if not (d/'response.body').exists():(d/'response.body').write_bytes(b'')
 metrics={k:envelope.get(k) if isinstance(envelope,dict) else None for k in ['done','done_reason','load_duration','total_duration','prompt_eval_count','prompt_eval_duration','eval_count','eval_duration']}
 if isinstance(metrics['eval_count'],int) and metrics['eval_count']>512:errors.append(dict(kind='output_budget_exceeded'));fatal=True
 if isinstance(metrics['prompt_eval_count'],int) and metrics['prompt_eval_count']+512>8192:errors.append(dict(kind='context_budget_exceeded'));fatal=True
 info.update(ended_at=now(),wall_seconds=round(time.monotonic()-started,6),response_sha256=sha((d/'response.body').read_bytes()),metrics=metrics,errors=errors)
 save(d/'metadata.json',info)
 result=dict(case=case,directory=case,wall_seconds=info['wall_seconds'],input_tokens=metrics['prompt_eval_count'],output_tokens=metrics['eval_count'],errors=errors,fatal=fatal,transport=transport)
 print(json.dumps(dict(state='finished',**result)),flush=True);return result

def main():
 started=time.monotonic();deadline=started+1200;run=P/'run';run.mkdir(exist_ok=False);summary=dict(started_at=now(),results=[],unexecuted=[],errors=[]);save(run/'started.json',summary);launched=False;items=[];reason='completed'
 try:
  settings,items=preflight();save(run/'integrity-before.json',dict(checked_at=now(),inputs_lock_sha256=sha((P/'inputs.lock.json').read_bytes()),criteria_sha256=sha((P/'PRELIMINARY_CRITERIA.md').read_bytes()),commit=subprocess.check_output(['git','-C',str(REPO),'rev-parse','HEAD'],text=True).strip(),profile_verified=True))
  launched=True;save(run/'docker-setup.json',docker(['compose','-f',str(REPO/'experiments/001-document-reader/ollama-cpu.compose.yaml'),'up','-d'],60))
  inspect=json.loads(docker(['inspect',CONTAINER])['stdout'])[0];save(run/'container.json',inspect)
  assert inspect['Config']['Image']=='ollama/ollama@sha256:1cabd20e1762a7a8444bf4a7110b346d923cd77ab6c97c984434140638c913ec'
  assert inspect['HostConfig']['NanoCpus']==8000000000 and inspect['HostConfig']['Memory']==8*1024**3 and not inspect['HostConfig'].get('DeviceRequests')
  for _ in range(20):
   try:runtime=dict(version=meta('/api/version'),tags=meta('/api/tags'),show=meta('/api/show',{'model':settings['model']}));break
   except Exception:time.sleep(.25)
  else:raise RuntimeError('Runtime unavailable')
  save(run/'runtime-before.json',runtime);assert runtime['version']['version']==settings['expected_ollama_version']
  model=next(m for m in runtime['tags']['models'] if m['name']==settings['model']);assert model['digest']==settings['expected_digest']
  for item in items:
   if time.monotonic()>=deadline-10:reason='overall_budget_exhausted';break
   row=capture(run,item,settings,deadline);summary['results'].append(row)
   if row['fatal']:reason='model_or_parameter_mismatch';break
   ps=meta('/api/ps');save(run/(item['case']+'-runtime-ps.json'),ps)
   for model in ps['models']:
    assert model['digest']==settings['expected_digest'] and model['size_vram']==0
    if 'context_length' in model:assert model['context_length']==8192
   log=docker(['logs','--timestamps','--since',summary['started_at'],CONTAINER]);text=log['stdout']+log['stderr']
   assert not re.search(r'truncated\s*=\s*[1-9]',text) and 'truncating input prompt' not in text.lower()
   for name,value in [('top_k',1),('top_p',1),('temp',0),('repeat_penalty',1),('n_threads',8),('n_ctx_slot',8192)]:assert all(float(v)==value for v in re.findall(r'\b'+name+r'\s*=\s*([0-9.]+)',text)),name
   if row['transport']:
    if deadline-time.monotonic()<30:reason='cannot_cancel_within_budget';break
    save(run/(item['case']+'-cancel.json'),docker(['restart',CONTAINER]))
 except Exception as e:summary['errors'].append(repr(e));reason='preflight_or_runtime_failure';(run/'exception.txt').write_text(traceback.format_exc())
 finally:
  attempted={r['case'] for r in summary['results']}
  if not items:items=read(P/'request-manifest.json')
  summary['unexecuted']=[dict(case=i['case'],reason=reason) for i in items if i['case'] not in attempted]
  if launched:
   try:
    log=docker(['logs','--timestamps','--since',summary['started_at'],CONTAINER],5);(run/'server.log').write_text(log['stdout']+log['stderr'])
   except Exception as e:summary['errors'].append('logs: '+repr(e))
   try:save(run/'service-stop.json',docker(['stop','--time','2',CONTAINER],5))
   except Exception as e:
    summary['errors'].append('stop: '+repr(e))
    try:save(run/'service-kill.json',docker(['kill',CONTAINER],4))
    except Exception as e:summary['errors'].append('kill: '+repr(e))
   try:save(run/'container-after.json',json.loads(docker(['inspect',CONTAINER],3)['stdout'])[0]['State'])
   except Exception as e:summary['errors'].append('stop verify: '+repr(e))
  summary.update(ended_at=now(),wall_seconds=round(time.monotonic()-started,6),stop_reason=reason);save(run/'summary.json',summary);print(json.dumps(summary),flush=True)
if __name__=='__main__':main()
