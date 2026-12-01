#!/usr/bin/env python3
"""One append-only execution of the six frozen Experiment 003 requests."""
import argparse, hashlib, json, signal, subprocess, sys, time, traceback
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from jsonschema import Draft202012Validator
from prepare import ROOT,build,raw,sha,span,verify_preservation

def now(): return datetime.now(timezone.utc).isoformat()
def save(path,value):
    with path.open('xb') as out: out.write(raw(value))
def metadata(base,path,body=None):
    request=Request(base+path,data=None if body is None else raw(body),headers={'Content-Type':'application/json'})
    with urlopen(request,timeout=10) as response: return json.load(response)
def source_map(target,mode,data):
    doc=target['document_id']; meta=data['metadata'][doc]
    result={target['source_id']:dict(document_id=doc,text=target['text'],span=target['span'],role='target'),target['local_context']['source_id']:dict(document_id=doc,text=target['local_context']['text'],span=target['local_context']['span'],role='local_context'),meta['status_id']:dict(document_id=doc,text=meta['status_quote'],span=meta['status_span'],role='provenance')}
    records={r['id']:r for r in data['memory']}
    if mode=='C':
        for packet in data['contexts'][target['id']]['rendered']:
            record=records[packet['source_id']]; other=data['metadata'][record['source']['document_id']]
            result[record['id']]=dict(document_id=other['id'],text=record['quote'],span=record['source']['span'],role='additional')
            result[other['status_id']]=dict(document_id=other['id'],text=other['status_quote'],span=other['status_span'],role='additional_provenance')
    return result

def validate(payload,schema,sources,texts,target):
    errors=[dict(kind='schema',path=list(e.absolute_path),message=e.message) for e in Draft202012Validator(schema).iter_errors(payload)]
    schema_valid=not errors; links=[]; claims=payload.get('claims',[]) if isinstance(payload,dict) else []
    if not isinstance(claims,list): claims=[]
    target_count=0
    for i,claim in enumerate(claims):
        if not isinstance(claim,dict): continue
        cited_target=False
        groups=[('evidence',claim.get('evidence',[]))]
        for group in ['reference_resolutions','alternatives']:
            if isinstance(claim.get(group),list):
                groups += [(f'{group}/{j}/evidence',v.get('evidence',[])) for j,v in enumerate(claim[group]) if isinstance(v,dict)]
        for group,evidence in groups:
            if not isinstance(evidence,list): continue
            for j,citation in enumerate(evidence):
                if not isinstance(citation,dict): continue
                identifier=citation.get('source_id'); quote=citation.get('quote'); src=sources.get(identifier) if isinstance(identifier,str) else None
                link=dict(claim_index=i,path=f'{group}/{j}',source_id=identifier,quote=quote,matches=[])
                if src is None: errors.append(dict(kind='unknown_source_id',claim_index=i,source_id=identifier))
                elif not isinstance(quote,str) or not quote: errors.append(dict(kind='empty_or_invalid_quote',claim_index=i,path=link['path']))
                else:
                    start=0
                    while True:
                        a=src['text'].find(quote,start)
                        if a<0: break
                        original=texts[src['document_id']]; absolute=src['span']['char_start']+a
                        position=span(original,absolute,absolute+len(quote))
                        assert original[position['char_start']:position['char_end']]==quote
                        assert original.encode()[position['byte_start']:position['byte_end']]==quote.encode()
                        link['matches'].append(dict(document_id=src['document_id'],**position)); start=a+1
                    if not link['matches']: errors.append(dict(kind='quote_not_in_declared_fragment',claim_index=i,path=link['path'],source_id=identifier))
                    if group=='evidence' and src['role']=='target' and link['matches']: cited_target=True
                links.append(link)
        if cited_target: target_count+=1
        else: errors.append(dict(kind='missing_exact_target_evidence',claim_index=i))
    return dict(schema_valid=schema_valid,claim_count=len(claims),claims_with_target_evidence=target_count,citation_count=len(links),exact_citation_count=sum(bool(l['matches']) for l in links),links=links,errors=errors,semantics_reviewed=False)

def docker(arguments,timeout=30):
    result=subprocess.run(['docker']+arguments,capture_output=True,text=True,timeout=timeout)
    if result.returncode: raise RuntimeError(result.stderr)
    return result.stdout + (result.stderr if arguments and arguments[0]=='logs' else '')

def capture(run,ordinal,name,data,settings,base,deadline):
    mode,tid=name.split('/'); target=next(t for t in data['targets'] if t['id']==tid)
    directory=run/f'{ordinal:02}-{mode}-{tid}';directory.mkdir()
    request_bytes=(ROOT/'requests'/f'{name}.json').read_bytes(); request=json.loads(request_bytes)
    (directory/'request.body').write_bytes(request_bytes)
    (directory/'context.json').write_bytes((ROOT/'prepared'/f'context-{tid}.json').read_bytes())
    sources=source_map(target,mode,data);save(directory/'supplied-sources.json',sources)
    start=time.monotonic(); timeout=min(settings['timeout_seconds'],deadline-start)
    meta=dict(request_id=name,ordinal=ordinal,started_at=now(),request_sha256=sha(request_bytes),model=settings['model'],model_digest=settings['expected_digest'],ollama_version=settings['expected_ollama_version'],timeout_seconds=timeout,endpoint=base+'/api/chat',inference_attempts=1)
    save(directory/'started.json',meta)
    print(json.dumps(dict(request=name,state='started',at=meta['started_at'])),flush=True)
    errors=[]; envelope=None; content=None; payload=None; response=None; json_valid=False
    result=dict(schema_valid=False,claim_count=0,claims_with_target_evidence=0,citation_count=0,exact_citation_count=0,links=[],errors=[],semantics_reviewed=False)
    def expired(*_): raise TimeoutError('Hard request wall-time budget reached')
    old=signal.signal(signal.SIGALRM,expired); signal.setitimer(signal.ITIMER_REAL,max(.001,timeout))
    try:
        with (directory/'response.body').open('xb') as output:
            try: response=urlopen(Request(base+'/api/chat',data=request_bytes,headers={'Content-Type':'application/json'},method='POST'),timeout=max(.001,timeout))
            except HTTPError as e: response=e
            meta.update(http_status=response.status,response_headers=dict(response.headers))
            while True:
                chunk=response.read(65536)
                if not chunk: break
                output.write(chunk);output.flush()
        if response.status!=200: errors.append(dict(kind='http',message=str(response.status)))
        envelope=json.loads((directory/'response.body').read_bytes());save(directory/'response.json',envelope)
        if envelope.get('model')!=settings['model']: errors.append(dict(kind='model_mismatch'))
        if not envelope.get('done') or envelope.get('done_reason')!='stop': errors.append(dict(kind='termination',message=str(envelope.get('done_reason'))))
        content=envelope.get('message',{}).get('content')
        if not isinstance(content,str): raise ValueError('Missing message.content string')
        (directory/'content.txt').write_bytes(content.encode())
        try:
            payload=json.loads(content);json_valid=True;save(directory/'claims.json',payload)
            result=validate(payload,request['format'],sources,data['texts'],target)
        except json.JSONDecodeError as e: errors.append(dict(kind='content_json',message=str(e)))
    except Exception as e:
        errors.append(dict(kind='transport_or_response',message=repr(e)))
        (directory/'exception.txt').write_text(traceback.format_exc())
    finally:
        signal.setitimer(signal.ITIMER_REAL,0); signal.signal(signal.SIGALRM,old)
        if response is not None: response.close()
    if not (directory/'response.body').exists(): (directory/'response.body').write_bytes(b'')
    meta.update(ended_at=now(),wall_seconds=round(time.monotonic()-start,6),response_sha256=sha((directory/'response.body').read_bytes()))
    metrics={k:envelope.get(k) if isinstance(envelope,dict) else None for k in ['done','done_reason','total_duration','load_duration','prompt_eval_count','prompt_eval_duration','eval_count','eval_duration']}
    input_count=metrics['prompt_eval_count'];output_count=metrics['eval_count']
    if isinstance(input_count,int) and input_count+settings['options']['num_predict']>settings['options']['num_ctx']: errors.append(dict(kind='context_budget_exceeded'))
    if isinstance(output_count,int) and output_count>settings['options']['num_predict']: errors.append(dict(kind='output_budget_exceeded'))
    meta['ollama_metrics']=metrics
    result['errors']=errors+result['errors'];result.update(json_valid=json_valid,passed=not result['errors'])
    save(directory/'metadata.json',meta);save(directory/'validation.json',result)
    row=dict(request_id=name,directory=directory.name,wall_seconds=meta['wall_seconds'],input_tokens=input_count,output_tokens=output_count,json_valid=json_valid,schema_valid=result['schema_valid'],claim_count=result['claim_count'],citation_count=result['citation_count'],exact_citation_count=result['exact_citation_count'],claims_with_target_evidence=result['claims_with_target_evidence'],errors=result['errors'],passed=result['passed'],ollama_metrics=metrics)
    print(json.dumps(dict(request=name,state='finished',seconds=row['wall_seconds'],input_tokens=input_count,output_tokens=output_count,errors=len(row['errors']))),flush=True)
    return row

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--base-url',default='http://127.0.0.1:11435');args=parser.parse_args()
    subprocess.run([sys.executable,str(ROOT/'prepare.py'),'--check'],check=True)
    data=build();settings=json.loads((ROOT/'protocol/settings-v1.json').read_bytes())
    for item in json.loads((ROOT/'execution/runner-lock-v1.json').read_bytes())['files']:
        assert sha((ROOT/item['path']).read_bytes())==item['sha256'],item['path']
    run=ROOT/'execution'/'pilot-001';run.mkdir(exist_ok=False)
    start=time.monotonic();deadline=start+1200
    summary=dict(started_at=now(),order=data['selection']['order'],results=[],preflight_errors=[],max_wall_seconds=1200)
    save(run/'started.json',dict(**summary,research_commit=subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip(),agent_annotation_sha256=sha((ROOT/'manual/agent-preliminary-v1.json').read_bytes())))
    compose=str(ROOT.parent/'001-document-reader/ollama-cpu.compose.yaml')
    try:
        save(run/'docker-setup.json',dict(stdout=docker(['compose','-f',compose,'up','-d'],timeout=60)))
        inspect=json.loads(docker(['inspect','scopus-2026-qwen25-reader']))[0]
        save(run/'container.json',inspect)
        assert not inspect['HostConfig'].get('DeviceRequests'),'GPU devices were requested'
        assert inspect['HostConfig']['NanoCpus']==8000000000
        assert inspect['HostConfig']['Memory']==8*1024**3
        assert all(m.get('RW') is False for m in inspect['Mounts'] if m['Destination']=='/model-store')
        for _ in range(20):
            try: version=metadata(args.base_url,'/api/version');break
            except Exception: time.sleep(.25)
        else: raise RuntimeError('Ollama API unavailable')
        runtime=dict(captured_at=now(),version=version,tags=metadata(args.base_url,'/api/tags'),show=metadata(args.base_url,'/api/show',{'model':settings['model']}),ps=metadata(args.base_url,'/api/ps'))
        save(run/'runtime-before.json',runtime)
        assert runtime['version']['version']==settings['expected_ollama_version']
        model=next(m for m in runtime['tags']['models'] if m['name']==settings['model'])
        assert model['digest']==settings['expected_digest']
        for i,name in enumerate(data['selection']['order'],1):
            if time.monotonic()>=deadline: raise TimeoutError('Pilot wall budget exhausted; no further calls')
            row=capture(run,i,name,data,settings,args.base_url,deadline);summary['results'].append(row)
            ps=metadata(args.base_url,'/api/ps');save(run/f'{i:02}-runtime-ps.json',ps)
            if any(m.get('size_vram',0)>0 for m in ps.get('models',[])): raise RuntimeError('CPU-only requirement violated')
            if any(e['kind']=='transport_or_response' for e in row['errors']):
                save(run/f'{i:02}-cancel.json',dict(stdout=docker(['restart','scopus-2026-qwen25-reader'],timeout=15),reason='Cancel timed-out/failed request without retry'))
            output=sum(r['output_tokens'] or 0 for r in summary['results']); prompt=sum(r['input_tokens'] or 0 for r in summary['results'])
            if output>9216 or prompt>37536 or output+prompt>46752: raise RuntimeError('Aggregate token budget exceeded')
    except Exception as e:
        summary['preflight_errors'].append(repr(e));(run/'exception.txt').write_text(traceback.format_exc())
    finally:
        summary.update(ended_at=now(),wall_seconds=round(time.monotonic()-start,6),attempted_requests=len(summary['results']),skipped_requests=data['selection']['order'][len(summary['results']):])
        save(run/'summary.json',summary)
        try: (run/'server.log').write_text(docker(['logs','--timestamps','scopus-2026-qwen25-reader'],timeout=10))
        except Exception as e: save(run/'log-capture-error.json',dict(error=repr(e)))
        print(json.dumps(dict(state='pilot_finished',requests=len(summary['results']),wall_seconds=summary['wall_seconds'],errors=summary['preflight_errors'])),flush=True)
if __name__=='__main__': main()
