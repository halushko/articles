#!/usr/bin/env python3
"""One bounded, append-only execution of the frozen Experiment 004 requests."""
import argparse,json,platform,re,signal,subprocess,sys,time,traceback
from datetime import datetime,timezone
from importlib.metadata import version
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from jsonschema import Draft202012Validator
from prepare import ROOT,REPO,build,read,encode,sha,restore_fragments
BASELINE='3d6207c61829dd0f1d045a946d5bab865af6b631'
CONTAINER='scopus-2026-qwen25-reader'
EXPECTED_IMAGE='ollama/ollama@sha256:1cabd20e1762a7a8444bf4a7110b346d923cd77ab6c97c984434140638c913ec'

def now():return datetime.now(timezone.utc).isoformat()
def save(path,value):
 with path.open('xb') as handle:handle.write(encode(value))
def docker(args,timeout=15):
 result=subprocess.run(['docker']+args,capture_output=True,text=True,timeout=timeout)
 record=dict(command=['docker']+args,exit_code=result.returncode,stdout=result.stdout,stderr=result.stderr)
 if result.returncode:raise RuntimeError(json.dumps(record))
 return record

def metadata(base,path,body=None,timeout=10):
 with urlopen(Request(base+path,data=None if body is None else encode(body),headers={'Content-Type':'application/json'}),timeout=timeout) as response:return json.load(response)

def validate(payload,request,window,text):
 schema_errors=[dict(kind='schema',path=list(e.absolute_path),message=e.message) for e in Draft202012Validator(request['format']).iter_errors(payload)]
 errors=list(schema_errors);restored=[];id_count=0;valid_id_count=0;echo=False
 if isinstance(payload,dict):
  user=json.loads(request['messages'][1]['content']);echo=payload.get('reference')==user['reference']['text']
  if not echo:errors.append(dict(kind='reference_mismatch',expected=user['reference']['text'],actual=payload.get('reference')))
  antecedents=payload.get('possible_antecedents',[])
  if isinstance(antecedents,list):
   for i,item in enumerate(antecedents):
    if not isinstance(item,dict) or not isinstance(item.get('fragment_ids'),list):continue
    identifiers=item['fragment_ids']
    for j,identifier in enumerate(identifiers):
     id_count+=1
     if not isinstance(identifier,str):errors.append(dict(kind='invalid_fragment_id',antecedent_index=i,id_index=j));continue
     try:
      link=restore_fragments([identifier],window,text)[0];link.update(antecedent_index=i,id_index=j,whitespace_only=not link['text'].strip(),document_id=window['document_id']);restored.append(link);valid_id_count+=1
     except ValueError:errors.append(dict(kind='fragment_not_in_this_request',antecedent_index=i,id_index=j,fragment_id=identifier))
 return dict(json_valid=True,schema_valid=not schema_errors,reference_matches=echo,id_count=id_count,visible_id_count=valid_id_count,restored_fragments=restored,errors=errors,semantics_reviewed=False)

def check_request(request,settings):
 for k in ['model','options','think','stream','keep_alive']:
  if request[k]!=settings[k]:raise ValueError('Frozen request/parameter mismatch: '+k)
 if [m['role'] for m in request['messages']]!=['system','user']:raise ValueError('Unexpected history/messages')

def capture(run,ordinal,item,data,settings,base,deadline):
 name=item['condition'];directory=run/(str(ordinal).zfill(2)+'-'+name.replace('/','-'));directory.mkdir()
 raw_request=(ROOT/item['path']).read_bytes()
 if sha(raw_request)!=item['request_sha256']:raise ValueError('Request hash mismatch: '+name)
 request=json.loads(raw_request);check_request(request,settings);window=data['windows'][name];text=data['texts'][window['document_id']]
 (directory/'request.body').write_bytes(raw_request);(directory/'window.json').write_bytes((ROOT/'prepared/windows'/ (name+'.json')).read_bytes());(directory/'source-window.txt').write_bytes(window['text'].encode())
 doc=next(d for d in read(ROOT/'source/manifest.json')['documents'] if d['id']==window['document_id'])
 save(directory/'source.json',dict(path=doc['path'],sha256=doc['sha256'],commit=doc['commit']))
 start=time.monotonic();timeout=min(180,deadline-start-10)
 if timeout<=0:raise TimeoutError('No request budget after cleanup reserve')
 meta=dict(condition=name,ordinal=ordinal,started_at=now(),request_sha256=sha(raw_request),model=settings['model'],model_digest=settings['expected_digest'],ollama_version=settings['expected_ollama_version'],endpoint=base+'/api/chat',timeout_seconds=timeout,inference_attempts=1,generation_parameters={k:settings[k] for k in ['options','think','stream','keep_alive']})
 save(directory/'started.json',meta);print(json.dumps(dict(state='started',condition=name,at=meta['started_at'])),flush=True)
 result=dict(json_valid=False,schema_valid=False,reference_matches=False,id_count=0,visible_id_count=0,restored_fragments=[],errors=[],semantics_reviewed=False)
 errors=[];envelope=None;response=None;fatal=False;transport_failure=False
 def expired(*_):raise TimeoutError('Hard request wall-time budget reached')
 previous=signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,timeout)
 try:
  with (directory/'response.body').open('xb') as output:
   try:response=urlopen(Request(base+'/api/chat',data=raw_request,headers={'Content-Type':'application/json'},method='POST'),timeout=timeout)
   except HTTPError as e:response=e
   meta.update(http_status=response.status,response_headers=dict(response.headers))
   while True:
    chunk=response.read(65536)
    if not chunk:break
    output.write(chunk);output.flush()
  if response.status!=200:errors.append(dict(kind='http',message=str(response.status)))
  envelope=json.loads((directory/'response.body').read_bytes());save(directory/'response.json',envelope)
  if not isinstance(envelope,dict):raise ValueError('Response envelope is not an object')
  if envelope.get('model')!=settings['model']:errors.append(dict(kind='response_model_mismatch'));fatal=True
  if envelope.get('done') is not True or envelope.get('done_reason')!='stop':errors.append(dict(kind='termination',reason=envelope.get('done_reason')))
  content=envelope.get('message',{}).get('content')
  if not isinstance(content,str):raise ValueError('No message.content string')
  (directory/'content.txt').write_bytes(content.encode())
  try:
   payload=json.loads(content);save(directory/'reading.json',payload);result=validate(payload,request,window,text)
  except json.JSONDecodeError as e:errors.append(dict(kind='content_json',message=str(e)))
 except Exception as e:
  partial=getattr(e,'partial',b'')
  if isinstance(partial,bytes) and partial:
   with (directory/'response.body').open('ab') as output:output.write(partial)
  errors.append(dict(kind='transport_or_response',message=repr(e)));transport_failure=True;(directory/'exception.txt').write_text(traceback.format_exc())
 finally:
  signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,previous)
  if response is not None:response.close()
 if not (directory/'response.body').exists():(directory/'response.body').write_bytes(b'')
 metrics={k:envelope.get(k) if isinstance(envelope,dict) else None for k in ['created_at','done','done_reason','total_duration','load_duration','prompt_eval_count','prompt_eval_duration','eval_count','eval_duration']}
 if isinstance(metrics['eval_count'],int) and metrics['eval_count']>1536:errors.append(dict(kind='output_budget_exceeded'));fatal=True
 if isinstance(metrics['prompt_eval_count'],int) and metrics['prompt_eval_count']+1536>8192:errors.append(dict(kind='context_budget_exceeded'));fatal=True
 meta.update(ended_at=now(),wall_seconds=round(time.monotonic()-start,6),response_sha256=sha((directory/'response.body').read_bytes()),ollama_metrics=metrics)
 result['errors']=errors+result['errors'];result['passed']=not result['errors']
 save(directory/'metadata.json',meta);save(directory/'validation.json',result);save(directory/'restored-fragments.json',result['restored_fragments'])
 row=dict(condition=name,directory=directory.name,wall_seconds=meta['wall_seconds'],input_tokens=metrics['prompt_eval_count'],output_tokens=metrics['eval_count'],json_valid=result['json_valid'],schema_valid=result['schema_valid'],reference_matches=result['reference_matches'],id_count=result['id_count'],visible_id_count=result['visible_id_count'],passed=result['passed'],errors=result['errors'],fatal=fatal,transport_failure=transport_failure,ollama_metrics=metrics)
 print(json.dumps(dict(state='finished',condition=name,seconds=row['wall_seconds'],input_tokens=row['input_tokens'],output_tokens=row['output_tokens'],errors=len(row['errors']))),flush=True)
 return row

def verify_baseline():
 lock=read(ROOT/'protocol-lock-v1.json')
 for item in lock['files']:
  raw=(ROOT/item['path']).read_bytes();assert sha(raw)==item['sha256'],item['path']
  original=subprocess.check_output(['git','-C',str(REPO),'show',BASELINE+':'+str((ROOT/item['path']).relative_to(REPO))]);assert original==raw,item['path']
 for item in read(ROOT/'execution/runner-lock-v1.json')['files']:assert sha((ROOT/item['path']).read_bytes())==item['sha256'],item['path']
 subprocess.run([sys.executable,str(ROOT/'prepare.py'),'--check'],check=True)
 return dict(baseline_commit=BASELINE,protected_preparation_files=len(lock['files']),annotation_sha256=sha((ROOT/'manual/agent-preliminary-v1.json').read_bytes()),settings_sha256=sha((ROOT/'protocol/settings-v1.json').read_bytes()),request_manifest_sha256=sha((ROOT/'prepared/request-manifest.json').read_bytes()),checked_at=now())

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--base-url',default='http://127.0.0.1:11435');args=parser.parse_args()
 start=time.monotonic();deadline=start+1200;run=ROOT/'execution/pilot-001';run.mkdir(exist_ok=False)
 summary=dict(started_at=now(),results=[],unexecuted=[],errors=[],budget_seconds=1200)
 save(run/'started.json',dict(**summary,research_commit=subprocess.check_output(['git','-C',str(REPO),'rev-parse','HEAD'],text=True).strip(),protocol_commit=BASELINE))
 launched=False;items=[];reason='completed';data=None
 try:
  save(run/'integrity-before.json',verify_baseline());data=build();settings=data['settings'];items=data['request_manifest']
  assert len(items)==12 and all(not i['alias_of'] for i in items)
  assert [i['condition'] for i in items]==[t+'/'+m for t in ['D01','D02','S01','S02'] for m in 'ABC']
  for item in items:check_request(json.loads((ROOT/item['path']).read_bytes()),settings)
  save(run/'order.json',[i['condition'] for i in items])
  compose=str(ROOT.parent/'001-document-reader/ollama-cpu.compose.yaml');launched=True;save(run/'docker-setup.json',docker(['compose','-f',compose,'up','-d'],timeout=60))
  config=json.loads(docker(['inspect',CONTAINER])['stdout'])[0];save(run/'container.json',config)
  assert config['Config']['Image']==EXPECTED_IMAGE,'Docker image mismatch'
  assert not config['HostConfig'].get('DeviceRequests'),'GPU device request'
  assert config['HostConfig']['NanoCpus']==8000000000 and config['HostConfig']['Memory']==8*1024**3,'CPU/memory profile mismatch'
  assert any(m['Destination']=='/model-store' and m['RW'] is False for m in config['Mounts']),'Model store profile mismatch'
  for _ in range(20):
   try:ollama=metadata(args.base_url,'/api/version');break
   except Exception:time.sleep(.25)
  else:raise RuntimeError('Ollama unavailable')
  runtime=dict(captured_at=now(),ollama=ollama,tags=metadata(args.base_url,'/api/tags'),show=metadata(args.base_url,'/api/show',{'model':settings['model']}),ps=metadata(args.base_url,'/api/ps'),python=platform.python_version(),jsonschema=version('jsonschema'),platform=platform.platform())
  save(run/'runtime-before.json',runtime)
  assert runtime['ollama']['version']==settings['expected_ollama_version'],'Ollama version mismatch'
  model=next(m for m in runtime['tags']['models'] if m['name']==settings['model']);assert model['digest']==settings['expected_digest'],'Model digest mismatch'
  for ordinal,item in enumerate(items,1):
   if time.monotonic()>=deadline-10:reason='overall_budget_exhausted';break
   row=capture(run,ordinal,item,data,settings,args.base_url,deadline);summary['results'].append(row)
   with (run/'journal.jsonl').open('ab') as journal:journal.write((json.dumps(row,ensure_ascii=False)+'\n').encode())
   if row['fatal']:reason='model_or_budget_mismatch';break
   remaining=deadline-time.monotonic()-10
   if remaining<=0:reason='overall_budget_exhausted';break
   ps=metadata(args.base_url,'/api/ps',timeout=min(10,remaining));save(run/f'{ordinal:02}-runtime-ps.json',ps)
   for m in ps.get('models',[]):
    assert m.get('size_vram',0)==0,'GPU execution detected'
    assert m['digest']==settings['expected_digest'],'Loaded digest mismatch'
    if 'context_length' in m:assert m['context_length']==8192,'Context parameter mismatch'
   log=docker(['logs','--timestamps','--since',summary['started_at'],CONTAINER],timeout=min(4,max(.1,deadline-time.monotonic()-10)))
   logtext=log['stdout']+log['stderr'];(run/row['directory']/'runtime-log.txt').write_text(logtext)
   observed={}
   for param,expected in [('top_k',1),('top_p',1),('repeat_penalty',1),('temp',0),('n_ctx',8192),('n_ctx_slot',8192),('n_threads',8)]:
    values=[float(v) for v in re.findall(r'\b'+param+r'\s*=\s*([0-9.]+)',logtext)];observed[param]=sorted(set(values))
    assert all(v==expected for v in values),'Effective parameter mismatch: '+param
   save(run/f'{ordinal:02}-observed-parameters.json',observed)
   assert not re.search(r'truncated\s*=\s*[1-9]',logtext),'Backend prompt truncation'
   assert 'truncating input prompt' not in logtext.lower(),'Backend prompt truncation'
   prompt=sum(r['input_tokens'] or 0 for r in summary['results']);generated=sum(r['output_tokens'] or 0 for r in summary['results'])
   if generated>18432 or prompt>75072 or generated+prompt>93504:reason='aggregate_token_budget_exceeded';break
   if row['transport_failure']:
    if deadline-time.monotonic()<30:reason='insufficient_budget_to_cancel_and_continue';break
    save(run/f'{ordinal:02}-cancel.json',docker(['restart',CONTAINER],timeout=15))
 except Exception as e:
  reason='preflight_or_runtime_failure';summary['errors'].append(repr(e));(run/'exception.txt').write_text(traceback.format_exc())
 finally:
  if not items:items=read(ROOT/'prepared/request-manifest.json')
  attempted={r['condition'] for r in summary['results']}
  summary['unexecuted']=[dict(condition=i['condition'],request_path=i['path'],request_sha256=i['request_sha256'],reason=reason) for i in items if i['condition'] not in attempted]
  if launched:
   try:
    logs=docker(['logs','--timestamps','--since',summary['started_at'],CONTAINER],timeout=4);(run/'server.log').write_text(logs['stdout']+logs['stderr'])
   except Exception as e:summary['errors'].append('log capture: '+repr(e))
   try:save(run/'service-stop.json',docker(['stop','--time','2',CONTAINER],timeout=5))
   except Exception as e:
    summary['errors'].append('stop: '+repr(e))
    try:save(run/'service-kill.json',docker(['kill',CONTAINER],timeout=4))
    except Exception as e:summary['errors'].append('kill: '+repr(e))
   try:save(run/'container-after.json',json.loads(docker(['inspect',CONTAINER],timeout=3)['stdout'])[0]['State'])
   except Exception as e:summary['errors'].append('stop verification: '+repr(e))
  summary.update(ended_at=now(),wall_seconds=round(time.monotonic()-start,6),attempted_requests=len(summary['results']),stop_reason=reason)
  save(run/'summary.json',summary);print(json.dumps(dict(state='pilot_finished',requests=len(summary['results']),unexecuted=len(summary['unexecuted']),wall_seconds=summary['wall_seconds'],errors=summary['errors'])),flush=True)
if __name__=='__main__':main()
