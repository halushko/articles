#!/usr/bin/env python3
"""Offline preparation and frozen input verification, with no model client."""
import argparse,json
from core import ROOT,REPO,RULES,SETTINGS,load_corpus,make_request,encoded,sha

def files(c):
 result={'prepared/corpus-index.json':encoded(dict(blocks=c['blocks'],sentences=c['sentences'])),'prepared/primary-tasks.json':encoded(c['primary'])}
 for task in c['primary']:
  name=task['id'];doc=c['documents'][task['document_id']]
  result['requests/'+name+'.json']=encoded(make_request(task));result['requests/'+name+'-text.txt']=task['text'].encode();result['requests/'+name+'-source.json']=encoded(dict(document_id=task['document_id'],source_path='source/'+doc['path'],source_sha256=doc['sha256'],span=task['span'],question=task['question'],kind=task['kind'],source_block_ids=task['source_block_ids']))
 return result

def check():
 for item in json.loads((ROOT/'inputs.lock.json').read_bytes())['files']:assert sha((ROOT/item['path']).read_bytes())==item['sha256'],item['path']
 for item in json.loads((ROOT/'preservation.json').read_bytes())['files']:assert sha((REPO/item['path']).read_bytes())==item['sha256'],item['path']
 assert (ROOT/'settings.json').read_bytes()==(REPO/'diagnostics/plain-reading-2026-12-01/settings.json').read_bytes()
 c=load_corpus()
 for path,raw in files(c).items():assert (ROOT/path).read_bytes()==raw,path
 assert len(c['primary'])+RULES['max_followups']<=RULES['max_requests']
 for task in c['primary']:
  q=make_request(task);assert 'format' not in q and [m['role'] for m in q['messages']]==['system','user'];assert q['options']['num_predict']==512
 return c
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
 if a.write:
  for path,raw in files(load_corpus()).items():
   file=ROOT/path;file.parent.mkdir(parents=True,exist_ok=True)
   with file.open('xb') as f:f.write(raw)
  print('Frozen 16 primary tasks; no model calls.')
 else:check();print('Original sources, profile, code lock and primary requests verified offline.')
