#!/usr/bin/env python3
"""Offline preparation only; no inference client or network access."""
import argparse, hashlib, json, math, re, sys, unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'002-segmentation/vendor'))
from fragment_segmenter.normalizer import normalize_document_text
from fragment_segmenter.partitioners.markdown_rule import MarkdownRulePartitioner
from fragment_segmenter.sentence_splitter import split_sentences

def raw(value): return (json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode()
def sha(value): return hashlib.sha256(value).hexdigest()
def span(text,a,b):
    return dict(char_start=a,char_end=b,byte_start=len(text[:a].encode()),byte_end=len(text[:b].encode()),line_start=text.count('\n',0,a)+1,line_end=text.count('\n',0,max(a,b-1))+1)
def terms(text,stopwords):
    return set(w for w in re.findall(r'[^\W_]+',unicodedata.normalize('NFKC',text).casefold()) if len(w)>=3 and w not in stopwords)
def choose_context(target,memory,metadata,selection,stopwords):
    query=terms(target['text']+' '+target['local_context']['text'],stopwords)
    bags=[terms(r['quote'],stopwords) for r in memory]
    df={t:sum(t in b for b in bags) for t in query}; ranked=[]
    for record,bag in zip(memory,bags):
        shared=query & bag
        if record['source']['document_id']==target['document_id'] or len(shared)<selection['minimum_shared_terms']: continue
        score=sum(math.log(1+(len(bags)-df[t]+.5)/(df[t]+.5)) for t in sorted(shared))/math.sqrt(max(1,len(bag)))
        ranked.append(dict(id=record['id'],document_id=record['source']['document_id'],path=record['source']['path'],start_char=record['source']['span']['char_start'],score=score,shared_terms=sorted(shared)))
    ranked.sort(key=lambda r:(-r['score'],r['path'],r['start_char'],r['id']))
    lookup={r['id']:r for r in memory}; selected=[]; rendered=[]; seen=set()
    for candidate in ranked:
        reason=None
        record=lookup[candidate['id']]; meta=metadata[candidate['document_id']]
        packet=dict(source_id=record['id'],path=record['source']['path'],document_kind=meta['kind'],statement_status='unreviewed excerpt; approval unknown',status_source_id=meta['status_id'],status_quote=meta['status_quote'],quote=record['quote'])
        if candidate['document_id'] in seen: reason='document_already_selected'
        elif len(selected)>=selection['max_context_records']: reason='record_limit'
        elif len(raw(rendered+[packet]))>selection['max_context_utf8_bytes']: reason='context_byte_limit'
        candidate['decision']=reason or 'selected'
        if reason: continue
        selected.append(dict(candidate)); rendered.append(packet); seen.add(candidate['document_id'])
    return dict(selected=selected,ranking=ranked,rendered=rendered,rendered_utf8_bytes=len(raw(rendered)),reason='selected' if selected else ('budget_excluded_all' if ranked else 'no_eligible_lexical_candidates'))
def build():
    selection=json.loads((ROOT/'protocol/selection-v1.json').read_bytes())
    stopwords=set((ROOT/'protocol/stopwords-v1.txt').read_text().split())
    manifest=json.loads((ROOT/'source/manifest.json').read_bytes()); texts={}; metadata={}; memory=[]; paragraphs={}
    for meta in manifest['documents']:
        data=(ROOT/'source'/meta['path']).read_bytes(); assert sha(data)==meta['sha256']
        text=data.decode(); assert normalize_document_text(text)==text
        doc=meta['id']; texts[doc]=text; pars=[]
        for block in MarkdownRulePartitioner().partition(doc,text):
            if block.block_type!='paragraph': continue
            a=text.find(block.text,block.source_position.char_start,block.source_position.char_end)
            assert a>=0
            pars.append(dict(id=f'{doc}:P{len(pars)+1:03}',text=block.text,span=span(text,a,a+len(block.text))))
        paragraphs[doc]=pars
        metadata[doc]={**meta,'status_id':pars[0]['id'],'status_quote':pars[0]['text'],'status_span':pars[0]['span']}
        for par in pars:
            cursor=par['span']['char_start']
            for i,sentence in enumerate(split_sentences(par['text']),1):
                a=text.find(sentence,cursor,par['span']['char_end']); assert a>=0; cursor=a+len(sentence)
                memory.append(dict(id=f"{par['id']}-S{i:02}",term_or_object=dict(surface_terms=sorted(terms(sentence,stopwords)),canonical_entity=None),literal_statement=sentence,quote=sentence,source=dict(document_id=doc,path=meta['path'],commit=manifest['commit'],sha256=meta['sha256'],span=span(text,a,cursor)),status=dict(document_kind=meta['kind'],utterance_type=None,decision_status=None,literal_record_state='unreviewed_source_excerpt'),reader_interpretation=None,unresolved_links=[dict(mention=m.group(),span=span(text,a+m.start(),a+m.end()),resolution=None) for m in re.finditer(r'\b(?:it|that|this|these|they|their)\b',sentence,re.I)]))
    targets=[]
    for spec in selection['pilot_targets']:
        record=next(r for r in memory if r['source']['document_id']==spec['document_id'] and r['quote'].startswith(spec['sentence_starts_with']))
        pars=paragraphs[spec['document_id']]; index=next(i for i,p in enumerate(pars) if p['span']['char_start']<=record['source']['span']['char_start']<p['span']['char_end'])
        first=index-1 if spec['local_context'].startswith('preceding') else index
        a=pars[first]['span']['char_start']; b=pars[index]['span']['char_end']; text=texts[spec['document_id']]
        targets.append(dict(id=spec['id'],document_id=spec['document_id'],source_id=record['id'],text=record['quote'],span=record['source']['span'],local_context=dict(source_id=spec['id']+':local',text=text[a:b],span=span(text,a,b))))
    contexts={t['id']:choose_context(t,memory,metadata,selection,stopwords) for t in targets}
    settings=json.loads((ROOT/'protocol/settings-v1.json').read_bytes()); schema=json.loads((ROOT/'protocol/reading.schema.json').read_bytes())
    system=(ROOT/'protocol/instruction-v1.txt').read_text()+'\n'+json.dumps(schema,ensure_ascii=False,sort_keys=True)
    requests={}
    for target in targets:
        meta=metadata[target['document_id']]
        for mode in 'ABC':
            user=dict(TARGET=dict(source_id=target['source_id'],text=target['text']),LOCAL_CONTEXT=target['local_context'],DOCUMENT_PROVENANCE=dict(document_kind=meta['kind'],source_id=meta['status_id'],quote=meta['status_quote']),ADDITIONAL_SOURCES=contexts[target['id']]['rendered'] if mode=='C' else [])
            requests[mode+'/'+target['id']]=dict(model=settings['model'],messages=[dict(role='system',content=system),dict(role='user',content=raw(user).decode())],format=schema,stream=False,think=False,keep_alive=settings['keep_alive'],options=settings['options'])
    return dict(targets=targets,contexts=contexts,requests=requests,memory=memory,texts=texts,metadata=metadata,selection=selection,stopwords=stopwords)
def artifacts(data):
    files={'prepared/targets.json':raw(data['targets']),'prepared/memory.json':raw(data['memory']),'prepared/source-metadata.json':raw(data['metadata'])}
    for identifier,packet in data['contexts'].items(): files['prepared/context-'+identifier+'.json']=raw(packet)
    for name,request in data['requests'].items(): files['requests/'+name+'.json']=raw(request)
    return files
def verify_preservation():
    manifest=json.loads((ROOT/'preservation-manifest.json').read_bytes())
    entries=manifest['files']
    for item in entries:
        assert sha((ROOT.parent.parent/item['path']).read_bytes())==item['sha256'],item['path']
def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--freeze',action='store_true'); parser.add_argument('--check',action='store_true'); args=parser.parse_args()
    verify_preservation(); data=build(); files=artifacts(data)
    lock=ROOT/'protocol-lock-v1.json'
    if not args.freeze:
        for item in json.loads(lock.read_bytes())['files']:
            assert sha((ROOT/item['path']).read_bytes())==item['sha256'],item['path']
    for path,content in files.items():
        destination=ROOT/path
        if args.freeze:
            destination.parent.mkdir(parents=True,exist_ok=True)
            with destination.open('xb') as handle: handle.write(content)
        else: assert destination.read_bytes()==content,path
    print(f'Offline verification: {len(data["memory"])} literal records, {len(data["targets"])} targets, {len(data["requests"])} requests. No inference.')
if __name__=='__main__': main()
