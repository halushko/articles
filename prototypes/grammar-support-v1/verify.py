#!/usr/bin/env python3
"""Offline provenance and structural checks; no parser or model execution."""
import hashlib,json,subprocess
from pathlib import Path
from support import utf16_to_char
P=Path(__file__).resolve().parent
R=P.parent.parent
load=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
 protected=load(P/'preservation.json')
 for f in protected['files']:assert sha(R/f['path'])==f['sha256'],f['path']
 for f in load(P/'rules-before-run.lock.json')['files']:assert sha(P/f['path'])==f['sha256'],f['path']
 source=(P/'source/front-desk.md').read_bytes();text=source.decode('utf-8')
 sentences=load(P/'results/sentences.json');expr=load(P/'results/expressions.json');inputs=load(P/'inputs/sentences.json')
 assert len(sentences)==len(inputs)==28
 assert len(expr)==len(load(P/'inputs/reader-expressions.json'))==27
 token_count=0
 for s,inp in zip(sentences,inputs):
  assert s['id']==inp['id'] and s['text']==inp['text'] and s['source_span']==inp['span']
  sp=s['source_span'];assert text[sp['char_start']:sp['char_end']]==s['text']
  assert source[sp['byte_start']:sp['byte_end']].decode()==s['text']
  assert not s.get('error') and s['tree']
  assert s['dependency_scheme']=='original Stanford Dependencies basic Extras.NONE'
  n=len(s['tokens']);token_count+=n
  for t in s['tokens']:
   a=utf16_to_char(s['text'],t['begin_utf16']);b=utf16_to_char(s['text'],t['end_utf16'])
   assert s['text'][a:b]==t['original']
   q=t['source_span'];assert source[q['byte_start']:q['byte_end']].decode()==t['original']
   assert text[q['char_start']:q['char_end']]==t['original'] and t['pos']
  for d in s['dependencies']:assert 0<=d['governor']<=n and 1<=d['dependent']<=n
  for c in s['constituents']:assert 0<=c['begin_token']<c['end_token']<=n
  for f in s['grammatical_features']:
   assert f['actor_established'] is False and f['business_precondition'] is None and f['scope_established'] is False
 by={s['id']:s for s in sentences}
 original=load(P/'inputs/reader-expressions.json')
 for e,raw in zip(expr,original):
  assert e['id']==raw['id'] and e['raw_expression']==raw['raw_expression']
  for c in e['candidates']:
   s=by[c['sentence_id']];assert s['paragraph_id']==e['paragraph_id']
   assert all(1<=i<=len(s['tokens']) for i in c['source_token_ids'])
   q=c['source_span'];assert source[q['byte_start']:q['byte_end']].decode()==c['source_envelope']
   assert c['scope_or_actor_semantically_established'] is False
   for f in c['frames']:
    clause=f['containing_clause']
    if clause:
     q=clause['span'];assert source[q['byte_start']:q['byte_end']].decode()==clause['text']
 meta=load(P/'results/parser/metadata.json');assert meta['exit_code']==0 and meta['llm_calls']==0
 assert meta['rules_lock_sha256']==sha(P/'rules-before-run.lock.json')
 stderr=(P/'results/parser/stderr.log').read_text();assert 'doPCFG=true doDep=false reranker=null' in stderr
 review=load(P/'results/agent-review.json');assert len(review['expression_reviews'])==27 and len(review['source_reviews'])==28
 changed=subprocess.check_output(['git','diff',protected['baseline_commit'],'--diff-filter=DMRT','--name-only'],cwd=R,text=True)
 assert not changed,changed
 print(json.dumps({'protected_files_checked':len(protected['files']),'sentences':len(sentences),'tokens_with_original_byte_mapping':token_count,'reader_lines':len(expr),'pre_run_lock':'unchanged','prior_materials':'unchanged','checks':'passed','semantic_correctness':'not tested'},indent=2))
if __name__=='__main__':main()
