#!/usr/bin/env python3
"""Offline Experiment 004 preparation; no model client or inference operation."""
import argparse,hashlib,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parent.parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT.parent/'002-segmentation/vendor'))
from fragment_segmenter.partitioners.markdown_rule import MarkdownRulePartitioner

def encode(value):return (json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode()
def sha(value):return hashlib.sha256(value).hexdigest()
def read(path):return json.loads(path.read_bytes())
def span(text,a,b):return dict(char_start=a,char_end=b,byte_start=len(text[:a].encode()),byte_end=len(text[:b].encode()),line_start=text.count('\n',0,a)+1,line_end=text.count('\n',0,max(a,b-1))+1)
def verify_upstream():
 for item in read(ROOT/'preservation-manifest.json')['files']+read(ROOT/'upstream.lock.json')['files']:
  if sha((REPO/item['path']).read_bytes())!=item['sha256']:raise ValueError('Changed upstream input: '+item['path'])
 original=ROOT.parent/'003-accumulated-reading/source'
 for copy in (ROOT/'source').rglob('*'):
  if copy.is_file():
   assert copy.read_bytes()==(original/copy.relative_to(ROOT/'source')).read_bytes(),'Source copy differs: '+str(copy)


def restore_fragments(identifiers,window,source_text):
    """Restore visible fragments only. ID existence is not semantic support."""
    supplied={f['id']:f for f in window['fragments']};restored=[]
    for identifier in identifiers:
        if identifier not in supplied:raise ValueError('Fragment is not visible in this request: '+identifier)
        fragment=supplied[identifier];p=fragment['span'];quote=source_text[p['char_start']:p['char_end']]
        assert quote==fragment['text']
        assert source_text.encode()[p['byte_start']:p['byte_end']]==quote.encode()
        restored.append(dict(id=identifier,text=quote,span=p))
    return restored

def make_window(sentences,index,count,text,headings):
 chosen=sentences[max(0,index-count):index+1];fragments=[];previous=None
 for sentence in chosen:
  if previous and previous['span']['char_end']<sentence['span']['char_start']:
   a,b=previous['span']['char_end'],sentence['span']['char_start']
   fragments.append(dict(id=previous['id']+'~'+sentence['id'],kind='intervening_text',text=text[a:b],span=span(text,a,b),contains_heading_ids=[h['id'] for h in headings if a<=h['span']['char_start'] and h['span']['char_end']<=b]))
  fragments.append(dict(id=sentence['id'],kind='sentence',text=sentence['text'],span=sentence['span'],contains_heading_ids=[]));previous=sentence
 a,b=chosen[0]['span']['char_start'],chosen[-1]['span']['char_end']
 assert ''.join(f['text'] for f in fragments)==text[a:b]
 return dict(document_id=sentences[index]['document_id'],target_id=sentences[index]['id'],requested_previous=count,actual_previous=len(chosen)-1,shortfall=count-(len(chosen)-1),sentence_ids=[s['id'] for s in chosen],crosses_paragraph_boundary=len({s['paragraph_id'] for s in chosen})>1,fragments=fragments,span=span(text,a,b),text=text[a:b])

def build():
 verify_upstream();selection=read(ROOT/'protocol/selection-v1.json');settings=read(ROOT/'protocol/settings-v1.json');schema=read(ROOT/'protocol/response.schema.json')
 texts={};headings={};index=[];by_doc={}
 manifest=read(ROOT/'source/manifest.json')
 for doc in manifest['documents']:
  raw=(ROOT/'source'/doc['path']).read_bytes();assert sha(raw)==doc['sha256'];text=raw.decode();texts[doc['id']]=text;headings[doc['id']]=[];by_doc[doc['id']]=[]
  for block in MarkdownRulePartitioner().partition(doc['id'],text):
   if block.block_type!='heading':continue
   a,b=block.source_position.char_start,block.source_position.char_end
   headings[doc['id']].append(dict(id=doc['id']+':H'+str(len(headings[doc['id']])+1).zfill(3),text=text[a:b],span=span(text,a,b)))
 memory=read(ROOT.parent/'003-accumulated-reading/prepared/memory.json')
 for r in memory:
  doc=r['source']['document_id'];text=texts[doc];pos=r['source']['span'];assert text[pos['char_start']:pos['char_end']]==r['quote'];assert pos==span(text,pos['char_start'],pos['char_end'])
  row=dict(id=r['id'],document_id=doc,path=r['source']['path'],paragraph_id=r['id'].rsplit('-S',1)[0],text=r['quote'],span=pos)
  index.append(row);by_doc[doc].append(row)
 for rows in by_doc.values():
  rows.sort(key=lambda r:r['span']['char_start'])
  assert all(a['span']['char_end']<=b['span']['char_start'] for a,b in zip(rows,rows[1:]))
 pattern=re.compile(selection['reference_pattern'],re.IGNORECASE|re.UNICODE);candidates=[]
 for s in index:
  matches=list(pattern.finditer(s['text']))
  for m in matches:
   a=s['span']['char_start']+m.start();b=s['span']['char_start']+m.end();doc=s['document_id'];ordinal=1+sum(p.group().casefold()==m.group().casefold() and p.start()<m.start() for p in matches)
   candidates.append(dict(id=s['id']+':R'+str(len([p for p in matches if p.start()<=m.start()])).zfill(2),sentence_id=s['id'],document_id=doc,path=s['path'],reference=m.group(),occurrence_in_target=ordinal,reference_span=span(texts[doc],a,b),sentence_text=s['text']))
 candidates.sort(key=lambda c:(c['path'],c['reference_span']['char_start'],c['sentence_id']))
 targets=[];seen=set()
 for diag in selection['diagnostics']:
  c=next(c for c in candidates if c['sentence_id']==diag['sentence_id'] and c['reference']==diag['reference']);seen.add(c['sentence_id']);targets.append(dict(id=diag['id'],candidate_id=c['id'],sentence_id=c['sentence_id'],document_id=c['document_id'],reference=c['reference'],occurrence_in_target=c['occurrence_in_target'],diagnostic=True,selection_reason='Previously discussed diagnostic; not an independent test.'))
 for c in candidates:
  if c['sentence_id'] in seen:continue
  count=sum(not t['diagnostic'] for t in targets)
  if count>=2:break
  targets.append(dict(id='S'+str(count+1).zfill(2),candidate_id=c['id'],sentence_id=c['sentence_id'],document_id=c['document_id'],reference=c['reference'],occurrence_in_target=c['occurrence_in_target'],diagnostic=False,selection_reason='First remaining occurrence in fixed lexical order, distinct sentence; no semantic-success filter.'));seen.add(c['sentence_id'])
 chosen={t['candidate_id']:t['id'] for t in targets}
 for c in candidates:c['selected_target_id']=chosen.get(c['id'])
 windows={};requests={};request_manifest=[];digests={}
 system=(ROOT/'protocol/instruction-v1.txt').read_text()+'\nJSON schema:\n'+json.dumps(schema,ensure_ascii=False,sort_keys=True)
 for target in targets:
  rows=by_doc[target['document_id']];i=next(i for i,r in enumerate(rows) if r['id']==target['sentence_id'])
  for mode,count in selection['contexts'].items():
   key=target['id']+'/'+mode;w=make_window(rows,i,count,texts[target['document_id']],headings[target['document_id']]);windows[key]=w
   user=dict(target_fragment_id=target['sentence_id'],reference=dict(text=target['reference'],occurrence_in_target=target['occurrence_in_target']),fragments=[{k:f[k] for k in ['id','kind','text']} for f in w['fragments']])
   q=dict(model=settings['model'],messages=[dict(role='system',content=system),dict(role='user',content=encode(user).decode())],format=schema,stream=settings['stream'],think=settings['think'],keep_alive=settings['keep_alive'],options=settings['options'])
   byte_count=sum(len(m['content'].encode()) for m in q['messages']);assert byte_count<=selection['max_input_content_utf8_bytes_per_request'],'No truncation permitted'
   digest=sha(encode(q));alias=digests.get(digest);digests[digest]=alias or key
   if not alias:requests[key]=q
   request_manifest.append(dict(condition=key,path='requests/'+(alias or key)+'.json',request_sha256=digest,alias_of=alias,input_content_utf8_bytes=byte_count,source_window_utf8_bytes=len(w['text'].encode()),source_window_characters=len(w['text']),actual_previous=w['actual_previous'],shortfall=w['shortfall'],crosses_paragraph_boundary=w['crosses_paragraph_boundary']))
 assert len(requests)<=12
 return dict(selection=selection,settings=settings,candidates=candidates,targets=targets,windows=windows,requests=requests,request_manifest=request_manifest,sentence_index=index,headings=headings,texts=texts)

def artifacts(data):
 result={f'prepared/{name}.json':encode(data[key]) for name,key in [('candidates','candidates'),('targets','targets'),('sentence-index','sentence_index'),('headings','headings'),('request-manifest','request_manifest')]}
 for key,w in data['windows'].items():result['prepared/windows/'+key+'.json']=encode(w)
 for key,q in data['requests'].items():result['requests/'+key+'.json']=encode(q)
 return result

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--freeze',action='store_true');parser.add_argument('--check',action='store_true');args=parser.parse_args();data=build()
 if not args.freeze:
  for item in read(ROOT/'protocol-lock-v1.json')['files']:assert sha((ROOT/item['path']).read_bytes())==item['sha256'],item['path']
 for path,content in artifacts(data).items():
  dest=ROOT/path
  if args.freeze:
   dest.parent.mkdir(parents=True,exist_ok=True)
   with dest.open('xb') as out:out.write(content)
  else:assert dest.read_bytes()==content,path
 print(json.dumps(dict(state='prepared_not_run',sentence_records=len(data['sentence_index']),candidates=len(data['candidates']),targets=len(data['targets']),requests=len(data['requests']),inference_calls=0)))
if __name__=='__main__':main()
