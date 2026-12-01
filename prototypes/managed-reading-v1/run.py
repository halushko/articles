#!/usr/bin/env python3
"""One bounded pilot: primary reading -> explicit gap queue -> three followups."""
import importlib.util,json,re,subprocess,time,traceback
from core import ROOT,REPO,RULES,SETTINGS,encoded,sha,load_corpus,make_request,build_registry,choose_followups,can_start
from prepare_inputs import check
SPEC=importlib.util.spec_from_file_location('frozen_plain_transport',REPO/'diagnostics/plain-reading-2026-12-01/run_once.py')
transport=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(transport)
transport.P=ROOT

def save(path,data):
 with path.open('xb') as f:f.write(encoded(data))
def materialize(task,c):
 name=task['id'];doc=c['documents'][task['document_id']];raw=encoded(make_request(task));paths={name+'.json':raw,name+'-text.txt':task['text'].encode(),name+'-source.json':encoded(dict(document_id=task['document_id'],source_path='source/'+doc['path'],source_sha256=doc['sha256'],span=task['span'],question=task['question'],kind=task['kind'],source_block_ids=task['source_block_ids']))}
 for file,content in paths.items():
  path=ROOT/'requests'/file
  if path.exists():assert path.read_bytes()==content,file
  else:
   with path.open('xb') as f:f.write(content)
 return dict(case=name,request_path='requests/'+name+'.json',sha256=sha(raw))
def get_record(task,result,run):
 path=run/task['id']/'answer.txt';answer=path.read_text() if path.exists() else None
 errors=list(result['errors'])
 if answer=='':errors.append(dict(kind='empty_answer'))
 return dict(task_id=task['id'],kind=task['kind'],paragraph_id=task.get('paragraph_id'),document_id=task['document_id'],answer=answer,errors=errors)
def main():
 start=time.monotonic();deadline=start+RULES['total_seconds'];run=ROOT/'run';run.mkdir(exist_ok=False)
 summary=dict(started_at=transport.now(),results=[],errors=[],stop_reason='completed',unexecuted=[]);save(run/'started.json',dict(**summary,commit=subprocess.check_output(['git','-C',str(REPO),'rev-parse','HEAD'],text=True).strip()))
 launched=False;c=None;primary_records=[];followup_records=[];selected=[];state=None;request_hashes=set();fatal=False
 try:
  c=check();save(run/'integrity-before.json',dict(inputs_lock_sha256=sha((ROOT/'inputs.lock.json').read_bytes()),rules_sha256=sha((ROOT/'rules.json').read_bytes()),settings_sha256=sha((ROOT/'settings.json').read_bytes()),source_documents=len(c['documents']),primary_tasks=len(c['primary'])))
  launched=True;save(run/'docker-setup.json',transport.docker(['compose','-f',str(REPO/'experiments/001-document-reader/ollama-cpu.compose.yaml'),'up','-d'],60))
  config=json.loads(transport.docker(['inspect',transport.CONTAINER])['stdout'])[0];save(run/'container.json',config)
  assert config['Config']['Image']=='ollama/ollama@sha256:1cabd20e1762a7a8444bf4a7110b346d923cd77ab6c97c984434140638c913ec'
  assert config['HostConfig']['NanoCpus']==8000000000 and config['HostConfig']['Memory']==8*1024**3 and not config['HostConfig'].get('DeviceRequests')
  for _ in range(20):
   try:runtime=dict(version=transport.meta('/api/version'),tags=transport.meta('/api/tags'),show=transport.meta('/api/show',{'model':SETTINGS['model']}));break
   except Exception:time.sleep(.25)
  else:raise RuntimeError('Ollama unavailable')
  save(run/'runtime-before.json',runtime);assert runtime['version']['version']==SETTINGS['expected_ollama_version'];model=next(m for m in runtime['tags']['models'] if m['name']==SETTINGS['model']);assert model['digest']==SETTINGS['expected_digest']
  def execute(task):
   nonlocal fatal
   if not can_start(len(summary['results']),deadline):summary['stop_reason']='budget_exhausted';return None
   item=materialize(task,c);assert item['sha256'] not in request_hashes,'Repeated payload forbidden';request_hashes.add(item['sha256'])
   result=transport.capture(run,item,SETTINGS,deadline);summary['results'].append(result);save(run/task['id']/'task.json',task)
   with (run/'journal.jsonl').open('ab') as f:f.write((json.dumps(dict(task_id=task['id'],kind=task['kind'],**result),ensure_ascii=False)+'\n').encode())
   if result['fatal'] or result['transport']:fatal=True;summary['stop_reason']='model_budget_or_transport_error'
   if deadline-time.monotonic()>25 and not fatal:
    ps=transport.meta('/api/ps');save(run/(task['id']+'-runtime-ps.json'),ps)
    for m in ps['models']:assert m['digest']==SETTINGS['expected_digest'] and m['size_vram']==0
    if ps['models'] and 'context_length' in ps['models'][0]:assert ps['models'][0]['context_length']==8192
    logs=transport.docker(['logs','--timestamps','--since',summary['started_at'],transport.CONTAINER],4);text=logs['stdout']+logs['stderr']
    assert not re.search(r'truncated\s*=\s*[1-9]',text) and 'truncating input prompt' not in text.lower()
    for key,value in [('top_k',1),('top_p',1),('temp',0),('repeat_penalty',1),('n_threads',8),('n_ctx_slot',8192)]:assert all(float(v)==value for v in re.findall(r'\b'+key+r'\s*=\s*([0-9.]+)',text)),key
   return result
  for task in c['primary']:
   if fatal:break
   result=execute(task)
   if result is None:break
   primary_records.append(get_record(task,result,run))
  save(run/'primary-records.json',primary_records)
  state=build_registry(primary_records,c);save(run/'registry-before-followups.json',state)
  selected=choose_followups(state,c);save(run/'queue-selection.json',dict(selected=selected,eligible=state['eligible_queue'],searches=state['searches']))
  for item in selected:
   task=item['task'];save(run/(task['id']+'-planned.json'),task)
  for item in selected:
   if fatal:break
   task=item['task'];result=execute(task)
   if result is None:break
   record=get_record(task,result,run);record['issue_id']=item['issue_id'];followup_records.append(record)
   issue=next(i for i in state['issues'] if i['id']==item['issue_id']);issue['followup_task_id']=task['id'];issue['completed_tasks'].append(task['id']);issue['status']='candidate_answer_recorded_unverified' if record['answer'] and not record['errors'] else 'technical_failure_recorded';issue['resolved_semantically']=False
   if item['route']=='object':
    mention=next(m for m in state['mentions'] if m['id']==issue['mention_id']);mention['candidate_descriptions'].append(dict(task_id=task['id'],answer=record['answer'],source_block_ids=task['source_block_ids'],accepted=False))
   if record['answer']:
    markers=[p for p in RULES['insufficiency_patterns'] if p.casefold() in record['answer'].casefold()]
    if markers:state['issues'].append(dict(id='followup-insuff-'+item['issue_id'],type='reader_reported_insufficiency',source_task_id=task['id'],source_span=task['span'],document_id=task['document_id'],reason='lexical marker in followup answer',markers=markers,status='open_no_recursive_read_this_pilot',route=None,completed_tasks=[task['id']]))
   if record['errors']:state['issues'].append(dict(id='followup-error-'+item['issue_id'],type='technical_error',source_task_id=task['id'],source_span=task['span'],document_id=task['document_id'],reason='followup technical error retained without retry',details=record['errors'],status='blocked_technical',route=None,completed_tasks=[task['id']]))
  save(run/'followup-records.json',followup_records);save(run/'registry-final.json',state)
  save(run/'candidate-links.json',[dict(issue_id=r['issue_id'],answer_task=r['task_id'],source_task=next(i for i in state['issues'] if i['id']==r['issue_id'])['trigger_task'],relation_kind='candidate_resolution' if r['kind']=='reference' else 'same_literal_label_candidate_description',target_source_ids=next(s['task']['source_block_ids'] for s in selected if s['issue_id']==r['issue_id']),accepted=False) for r in followup_records])
 except Exception as e:
  summary['errors'].append(repr(e));summary['stop_reason']='preflight_or_runtime_failure';(run/'exception.txt').write_text(traceback.format_exc())
 finally:
  if c is not None:
   planned_map={t['id']:t for t in c['primary']+[s['task'] for s in selected]}
   recorded={r['task_id'] for r in primary_records+followup_records}
   for result in summary['results']:
    identifier=result['case']
    if identifier not in recorded and identifier in planned_map:
     task=planned_map[identifier];record=get_record(task,result,run)
     if task['kind'] in ['mentions','actions']:primary_records.append(record)
     else:
      record['issue_id']=next(s['issue_id'] for s in selected if s['task']['id']==identifier);followup_records.append(record)
   if state is None:state=build_registry(primary_records,c)
   if not (run/'primary-records.json').exists():save(run/'primary-records.json',primary_records)
   if not (run/'followup-records.json').exists():save(run/'followup-records.json',followup_records)
   done={r['task_id'] for r in primary_records+followup_records};planned=c['primary']+[s['task'] for s in selected]
   summary['unexecuted']=[dict(task_id=t['id'],kind=t['kind'],reason=summary['stop_reason']) for t in planned if t['id'] not in done]
   delivered={r['task_id'] for r in primary_records if r['answer'] is not None and not r['errors']};fully=[p for p in c['main_paragraphs'] if all(p['id'].split(':')[1]+'-'+k in delivered for k in ['mentions','actions'])]
   summary['frontier']=dict(primary_planned=len(c['primary']),primary_attempted=len(primary_records),primary_normal_text_responses=len(delivered),body_paragraphs=len(c['main_paragraphs']),both_tasks_completed_paragraphs=[p['id'] for p in fully],last_primary_task=primary_records[-1]['task_id'] if primary_records else None,last_complete_paragraph_span=fully[-1]['span'] if fully else None,meaning_coverage='not established by task delivery')
  if state is not None and not (run/'registry-final.json').exists():save(run/'registry-final.json',state)
  if launched:
   try:
    logs=transport.docker(['logs','--timestamps','--since',summary['started_at'],transport.CONTAINER],4);(run/'server.log').write_text(logs['stdout']+logs['stderr'])
   except Exception as e:summary['errors'].append('logs: '+repr(e))
   try:save(run/'service-stop.json',transport.docker(['stop','--time','2',transport.CONTAINER],5))
   except Exception as e:
    summary['errors'].append('stop: '+repr(e))
    try:save(run/'service-kill.json',transport.docker(['kill',transport.CONTAINER],4))
    except Exception as e:summary['errors'].append('kill: '+repr(e))
   try:save(run/'container-after.json',json.loads(transport.docker(['inspect',transport.CONTAINER],3)['stdout'])[0]['State'])
   except Exception as e:summary['errors'].append('stop verify: '+repr(e))
  summary.update(ended_at=transport.now(),wall_seconds=round(time.monotonic()-start,6),primary_response_records=len(primary_records),followup_response_records=len(followup_records));save(run/'summary.json',summary);print(json.dumps(dict(state='finished',requests=len(summary['results']),seconds=summary['wall_seconds'],errors=summary['errors'],frontier=summary.get('frontier'))),flush=True)
if __name__=='__main__':main()
