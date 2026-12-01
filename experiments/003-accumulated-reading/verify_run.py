#!/usr/bin/env python3
"""Offline integrity and budget checks; never makes HTTP requests."""
import json,subprocess,sys
from datetime import datetime
from pathlib import Path
from pilot import ROOT,build,raw,sha,source_map,validate
RUN=ROOT/'execution/pilot-001'
def main():
 subprocess.run([sys.executable,str(ROOT/'prepare.py'),'--check'],check=True)
 for item in json.loads((ROOT/'execution/runner-lock-v1.json').read_bytes())['files']: assert sha((ROOT/item['path']).read_bytes())==item['sha256'],item['path']
 data=build();summary=json.loads((RUN/'summary.json').read_bytes());start=json.loads((RUN/'started.json').read_bytes())
 annotation=json.loads((ROOT/'manual/agent-preliminary-v1.json').read_bytes())
 assert annotation['requires_human_verification'] and annotation['not_gold']
 assert datetime.fromisoformat(annotation['created_at'])<datetime.fromisoformat(start['started_at'])
 assert sha((ROOT/'manual/agent-preliminary-v1.json').read_bytes())==start['agent_annotation_sha256']
 assert [r['request_id'] for r in summary['results']]==data['selection']['order'];assert len(summary['results'])==6
 assert summary['wall_seconds']<=1200 and not summary['skipped_requests'] and not summary['preflight_errors']
 previous=datetime.fromisoformat(start['started_at']);output=0;prompt=0
 for i,row in enumerate(summary['results'],1):
  directory=RUN/row['directory'];meta=json.loads((directory/'metadata.json').read_bytes());name=row['request_id'];mode,tid=name.split('/');target=next(t for t in data['targets'] if t['id']==tid)
  assert meta['ordinal']==i and meta['inference_attempts']==1
  assert datetime.fromisoformat(meta['started_at'])>=previous;previous=datetime.fromisoformat(meta['ended_at'])
  assert row['wall_seconds']<=181,'Allow only sub-second timeout/capture overhead'
  assert (directory/'request.body').read_bytes()==(ROOT/'requests'/f'{name}.json').read_bytes()
  assert sha((directory/'request.body').read_bytes())==meta['request_sha256']
  assert sha((directory/'response.body').read_bytes())==meta['response_sha256']
  assert (directory/'context.json').read_bytes()==(ROOT/f'prepared/context-{tid}.json').read_bytes()
  sources=source_map(target,mode,data);assert json.loads((directory/'supplied-sources.json').read_bytes())==sources
  if (directory/'claims.json').exists():
   claims=json.loads((directory/'claims.json').read_bytes());request=json.loads((directory/'request.body').read_bytes());result=validate(claims,request['format'],sources,data['texts'],target)
   recorded=json.loads((directory/'validation.json').read_bytes())
   for key in ['schema_valid','claim_count','claims_with_target_evidence','citation_count','exact_citation_count','links']: assert result[key]==recorded[key],(name,key)
   for error in result['errors']: assert error in recorded['errors']
  if row['input_tokens'] is not None: assert row['input_tokens']+1536<=8192;prompt+=row['input_tokens']
  if row['output_tokens'] is not None: assert row['output_tokens']<=1536;output+=row['output_tokens']
 assert output<=9216 and prompt<=37536 and output+prompt<=46752
 logs=(RUN/'server.log').read_text();chats=[line for line in logs.splitlines() if 'POST' in line and '"/api/chat"' in line]
 assert len(chats)==6,('Server log chat count',len(chats))
 assert 'truncating input prompt' not in logs.lower(),'Backend reported truncation'
 print(json.dumps(dict(verified=True,requests=6,server_chat_requests=len(chats),known_prompt_tokens=prompt,known_output_tokens=output,pilot_wall_seconds=summary['wall_seconds'],semantic_correctness='not asserted; separate agent review needs human verification'),indent=2))
if __name__=='__main__':main()
