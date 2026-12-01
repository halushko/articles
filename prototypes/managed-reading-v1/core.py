"""Deterministic, source-linked scheduling and candidate bookkeeping; no inference."""
import hashlib,json,re,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parent.parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(REPO/'experiments/002-segmentation/vendor'))
from fragment_segmenter.partitioners.markdown_rule import MarkdownRulePartitioner
from fragment_segmenter.sentence_splitter import split_sentences
from fragment_segmenter.normalizer import normalize_document_text
RULES=json.loads((ROOT/'rules.json').read_bytes())
SETTINGS=json.loads((ROOT/'settings.json').read_bytes())
def encoded(value):return (json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode()
def sha(raw):return hashlib.sha256(raw).hexdigest()
def span(text,a,b):return dict(char_start=a,char_end=b,byte_start=len(text[:a].encode()),byte_end=len(text[:b].encode()),line_start=text.count('\n',0,a)+1,line_end=text.count('\n',0,max(a,b-1))+1)
def literal_matches(expression,text):
 if not expression:return []
 pattern=(r'(?<!\w)' if expression[0].isalnum() else '')+re.escape(expression)+(r'(?!\w)' if expression[-1].isalnum() else '')
 return list(re.finditer(pattern,text))
def load_corpus():
 manifest=json.loads((ROOT/'source/manifest.json').read_bytes());texts={};blocks=[];sentences=[];documents={}
 for doc in manifest['documents']:
  raw=(ROOT/'source'/doc['path']).read_bytes();assert sha(raw)==doc['sha256'];text=raw.decode();assert normalize_document_text(text)==text;texts[doc['id']]=text;documents[doc['id']]=doc;pnum=0
  for number,b in enumerate(MarkdownRulePartitioner().partition(doc['id'],text),1):
   a,z=b.source_position.char_start,b.source_position.char_end
   if b.block_type=='paragraph':
    pnum+=1;a=text.index(b.text,a,z);z=a+len(b.text);identifier=f'{doc["id"]}:P{pnum:03}'
   else:identifier=f'{doc["id"]}:B{number:03}'
   row=dict(id=identifier,document_id=doc['id'],path=doc['path'],kind=b.block_type,text=text[a:z],span=span(text,a,z));blocks.append(row)
   if b.block_type=='paragraph':
    cursor=a
    for n,part in enumerate(split_sentences(row['text']),1):
     start=text.index(part,cursor,z);end=start+len(part);sentences.append(dict(id=identifier+f'-S{n:02}',paragraph_id=identifier,document_id=doc['id'],path=doc['path'],kind='sentence',text=part,span=span(text,start,end)));cursor=end
 previous=json.loads((REPO/'experiments/004-local-reference-context/prepared/sentence-index.json').read_bytes());lookup={s['id']:s for s in sentences};assert len(lookup)==len(previous)==198
 for old in previous:
  assert lookup[old['id']]['text']==old['text'] and lookup[old['id']]['span']==old['span']
 main=[p for p in blocks if p['document_id']==RULES['main_document'] and p['kind']=='paragraph'];primary=[]
 for p in main:
  for kind in ['mentions','actions']:primary.append(dict(id=p['id'].split(':')[1]+'-'+kind,kind=kind,paragraph_id=p['id'],document_id=p['document_id'],text=p['text'],span=p['span'],question=RULES['questions'][kind],source_block_ids=[p['id']]))
 return dict(documents=documents,texts=texts,blocks=blocks,sentences=sentences,main_paragraphs=main,primary=primary)
def unwrap(value):
 value=re.sub(r'^\s*(?:[-*•]\s+|\d+[.)]\s+)','',value).strip()
 value=re.sub(r'^(?:participants?|objects?|labels?|entities|actions?)\s*:\s*','',value,flags=re.I).strip()
 for a,b in [('"','"'),("'","'"),('“','”'),('`','`')]:
  if len(value)>=2 and value.startswith(a) and value.endswith(b):value=value[1:-1].strip();break
 return value

def parse_expressions(answer,paragraph,corpus):
 insuff=[dict(pattern=p,start=m.start(),end=m.end()) for p in RULES['insufficiency_patterns'] for m in re.finditer(re.escape(p),answer,re.I)]
 no_items=bool(re.match(r'^\s*(?:none\b|no (?:actions|participants|objects|labels|entities)\b)',answer,re.I))
 matched=[];unmatched=[]
 for rawline in answer.splitlines():
  value=unwrap(rawline)
  if not value or value.endswith(':') or no_items or any(re.search(re.escape(p),value,re.I) for p in RULES['insufficiency_patterns']):continue
  parts=[value] if literal_matches(value,paragraph['text']) else [unwrap(p) for p in re.split(r'[,;]',value)]
  for part in parts:
   if not part:continue
   hits=literal_matches(part,paragraph['text'])
   if hits:
    matched.append(dict(raw_line=rawline,expression=part,presentation_changed=part!=rawline,matches=[span(corpus['texts'][paragraph['document_id']],paragraph['span']['char_start']+h.start(),paragraph['span']['char_start']+h.end()) for h in hits]))
   else:unmatched.append(dict(raw_line=rawline,attempted_expression=part,reason='no_exact_original_substring'))
 return dict(matched=matched,unmatched=unmatched,insufficiency=insuff,no_items_reported=no_items)
def exact_search(expression,corpus,origin_doc,origin_block):
 hits=[]
 for block in corpus['blocks']:
  matches=literal_matches(expression,block['text'])
  if not matches:continue
  hits.append(dict(**block,occurrences=[span(corpus['texts'][block['document_id']],block['span']['char_start']+m.start(),block['span']['char_start']+m.end()) for m in matches]))
 hits.sort(key=lambda h:(h['document_id']==origin_doc,h['id']==origin_block,-len(h['occurrences']),h['path'],h['span']['char_start']))
 return hits

def reference_window(sentence,corpus):
 rows=sorted([s for s in corpus['sentences'] if s['document_id']==sentence['document_id']],key=lambda s:s['span']['char_start']);i=next(i for i,s in enumerate(rows) if s['id']==sentence['id']);selected=rows[max(0,i-1):i+2];a=selected[0]['span']['char_start'];b=selected[-1]['span']['char_end'];text=corpus['texts'][sentence['document_id']]
 return dict(document_id=sentence['document_id'],text=text[a:b],span=span(text,a,b),sentence_ids=[s['id'] for s in selected],target_sentence_number=1+(i>0),has_previous=i>0,has_next=i+1<len(rows))
def build_registry(records,corpus):
 paragraphs={p['id']:p for p in corpus['main_paragraphs']};issues=[];mentions=[];actions=[];parses=[];seen=set();pattern=re.compile(RULES['reference_pattern'],re.I)
 def issue(kind,record,p,reason,position,**extra):
  entry=dict(id=f'Q{len(issues)+1:04}',type=kind,paragraph_id=p['id'],document_id=p['document_id'],source_span=p['span'],trigger_task=record['task_id'],reason=reason,char_start=position,completed_tasks=[r['task_id'] for r in records if r['paragraph_id']==p['id']],status='open',**extra);issues.append(entry)
 for record in records:
  p=paragraphs[record['paragraph_id']]
  if record['errors']:issue('technical_error',record,p,'transport/termination/processing error; no claim about reader comprehension',p['span']['char_start'],route=None,details=record['errors'])
  answer=record.get('answer')
  if not answer:continue
  seen.add(p['id']);parsed=parse_expressions(answer,p,corpus);parses.append(dict(task_id=record['task_id'],**parsed))
  if parsed['insufficiency']:issue('reader_reported_insufficiency',record,p,'lexical insufficiency marker in full answer, not independently verified semantics',p['span']['char_start'],route=None,markers=parsed['insufficiency'])
  if parsed['unmatched']:issue('technical_error',record,p,'expression_alignment_failure; unaligned text retained, not proven semantic failure',p['span']['char_start'],route=None,details=parsed['unmatched'])
  for item in parsed['matched']:
   entity=dict(id=('M' if record['kind']=='mentions' else 'A')+str(len(mentions) if record['kind']=='mentions' else len(actions)).zfill(4),task_id=record['task_id'],paragraph_id=p['id'],document_id=p['document_id'],verified_semantically=False,**item)
   if record['kind']=='mentions':
    entity.update(description_established=False,candidate_descriptions=[]);mentions.append(entity);e=item['expression']
    if len(e)<=RULES['object_label_max_chars'] and len(e.split())<=RULES['object_label_max_words'] and sum(ch.isalpha() for ch in e)>=3 and not pattern.fullmatch(e):
     issue('object_description_unknown',record,p,'literal mention recorded; no accepted description relation, which initial task did not request',item['matches'][0]['char_start'],route='object',expression=e,mention_id=entity['id'],description_established=False)
   else:actions.append(entity)
 for p in corpus['main_paragraphs']:
  if p['id'] not in seen:continue
  record=next(r for r in records if r['paragraph_id']==p['id'] and r.get('answer'))
  for m in pattern.finditer(p['text']):
   absolute=p['span']['char_start']+m.start();sentence=next((s for s in corpus['sentences'] if s['paragraph_id']==p['id'] and s['span']['char_start']<=absolute<s['span']['char_end']),None)
   if sentence:
    before=p['text'][sentence['span']['char_start']-p['span']['char_start']:m.start()];occurrence=1+len(list(re.finditer(r'\b'+re.escape(m.group())+r'\b',before,re.I)))
    issue('reference_unbound',record,p,'lexical reference candidate; no referent binding recorded, not proof the reader failed',absolute,route='reference',word=m.group(),sentence_id=sentence['id'],occurrence=occurrence,reference_span=span(corpus['texts'][p['document_id']],absolute,absolute+len(m.group())))
 return dict(mentions=mentions,actions=actions,parses=parses,issues=issues)
def choose_followups(state,corpus):
 eligible=[];searches=[];sents={s['id']:s for s in corpus['sentences']}
 for issue in state['issues']:
  if issue['route']=='reference':
   window=reference_window(sents[issue['sentence_id']],corpus);question=RULES['questions']['reference'].format(word=issue['word'],occurrence=issue['occurrence'],sentence_number=window['target_sentence_number']);task=dict(kind='reference',document_id=issue['document_id'],text=window['text'],span=window['span'],question=question,source_block_ids=window['sentence_ids'],context_policy=window)
  elif issue['route']=='object':
   matches=exact_search(issue['expression'],corpus,issue['document_id'],issue['paragraph_id']);searches.append(dict(issue_id=issue['id'],expression=issue['expression'],ranked_candidates=matches));outside=[m for m in matches if m['document_id']!=issue['document_id']]
   if not outside:issue['status']='no_other_document_exact_hit';continue
   block=outside[0];task=dict(kind='object',document_id=block['document_id'],text=block['text'],span=block['span'],question=RULES['questions']['object'].format(expression=issue['expression']),source_block_ids=[block['id']])
  else:continue
  eligible.append(dict(issue_id=issue['id'],route=issue['route'],char_start=issue['char_start'],task=task))
 eligible.sort(key=lambda r:(r['char_start'],r['issue_id']));selected=[];seen=set()
 def add(candidate):
  if candidate is None or candidate['issue_id'] in {s['issue_id'] for s in selected}:return
  candidate['task']['id']='followup-'+candidate['issue_id'];key=sha(encoded(make_request(candidate['task'])))
  if key in seen:return
  selected.append(candidate);seen.add(key)
 for route in ['reference','object']:add(next((r for r in eligible if r['route']==route),None))
 for candidate in eligible:
  if len(selected)>=RULES['max_followups']:break
  add(candidate)
 state['searches']=searches;state['eligible_queue']=eligible;state['selected_issue_ids']=[s['issue_id'] for s in selected]
 for issue in state['issues']:
  if issue['id'] in state['selected_issue_ids']:issue['status']='selected_for_one_reading'
 return selected

def make_request(task):return dict(model=SETTINGS['model'],messages=[dict(role='system',content=RULES['system']),dict(role='user',content=task['text']+'\n\n'+task['question'])],stream=SETTINGS['stream'],think=SETTINGS['think'],keep_alive=SETTINGS['keep_alive'],options=SETTINGS['options'])
def can_start(count,deadline):return count<RULES['max_requests'] and time.monotonic()<deadline-RULES['cleanup_reserve_seconds']
