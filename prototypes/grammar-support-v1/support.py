"""Small fixed grammar-carrying rules; no semantic acceptance or model calls."""
import json,re
from pathlib import Path
RULES=json.loads((Path(__file__).parent/'rules.json').read_bytes())
def utf16_to_char(text,offset):
 raw=text.encode('utf-16-le');prefix=raw[:offset*2]
 if len(prefix)!=offset*2:raise ValueError('Offset outside UTF-16 string')
 try:return len(prefix.decode('utf-16-le'))
 except UnicodeDecodeError as e:raise ValueError('Offset splits a surrogate pair') from e

def align_tokens(words,tokens,limit=32):
 """All bounded ordered-subsequence candidates; a derivative, not an exact quote."""
 wanted=[w.casefold() for w in words];results=[];overflow=False
 def search(i,start,path,morph):
  nonlocal overflow
  if len(results)>=limit:overflow=True;return
  if i==len(wanted):
   gaps=any(b!=a+1 for a,b in zip(path,path[1:]));method=('source_lemma' if morph else 'case_whitespace_tokens')+('_ordered_gaps' if gaps else '')
   results.append(dict(indices=path,method=method,overflow=False));return
  for j in range(start,len(tokens)):
   token=tokens[j];forms={str(token.get('word','')).casefold(),str(token.get('original','')).casefold()};lemma=str(token.get('lemma') or '').casefold()
   if wanted[i] in forms or wanted[i]==lemma:
    search(i+1,j+1,path+[token['index']],morph or wanted[i] not in forms)
    if overflow:break
 if wanted:search(0,0,[],False)
 for r in results:r['overflow']=overflow
 return results

def grammar_features(sentence):
 tokens={t['index']:t for t in sentence['tokens']};deps=sentence.get('dependencies',[]);children={i:[] for i in tokens}
 for edge in deps:
  if edge['governor'] in children:children[edge['governor']].append(edge)
 aux={d['dependent'] for d in deps if d['relation'] in ['aux','auxpass','cop']}
 heads={i for i,t in tokens.items() if str(t.get('pos','')).startswith('VB') and i not in aux}
 heads|={d['governor'] for d in deps if d['relation']=='cop'}
 heads|={d['dependent'] for d in deps if d['relation'] in ['root','advcl','ccomp','xcomp']}
 def descendants(head):
  seen={head};todo=[head]
  while todo:
   for d in children.get(todo.pop(),[]):
    if d['relation'] in RULES['context_relations']+['conj']:continue
    if d['dependent'] not in seen:seen.add(d['dependent']);todo.append(d['dependent'])
  return seen
 features=[]
 for head in sorted(heads):
  t=tokens[head];edges=children[head];incoming=[d for d in deps if d['dependent']==head and d['governor'] in tokens]
  subjects=[e for e in edges if e['relation'] in RULES['subject_relations']];complements=[e for e in edges if e['relation'] in RULES['complement_relations'] or e['relation']=='prep'];clauses=[e for e in edges if e['relation'] in RULES['context_relations']]
  local=descendants(head);restrictors=[dict(index=i,word=tokens[i]['original'],dependency_paths=[d for d in deps if d['dependent']==i]) for i in sorted(local) if str(tokens[i].get('lemma') or tokens[i]['word']).casefold() in RULES['restrictor_words']]
  governing=[dict(index=d['governor'],word=tokens[d['governor']]['original'],relation=d['relation']) for d in incoming if str(tokens[d['governor']].get('lemma') or '').casefold() in RULES['governing_verbs'] and d['relation'] in ['xcomp','ccomp','dobj','vmod']]
  passive=any(d['relation'] in ['auxpass','nsubjpass','csubjpass'] for d in edges)
  agents=[d for d in edges if d['relation']=='agent']
  for e in edges:
   if e['relation']=='prep' and tokens[e['dependent']]['word'].casefold()=='by':agents.extend(children.get(e['dependent'],[]))
  copular=any(d['relation']=='cop' for d in edges)
  # This is a morphology/tree-shape candidate, not a discourse determination.
  vp_shape=any(str(n.get('label','')).split('-')[0]=='VP' and n['begin_token']<=head-1<n['end_token'] for n in sentence.get('constituents',[]))
  imperative=t.get('pos')=='VB' and any(d['relation']=='root' and d['dependent']==head for d in deps) and not subjects and vp_shape
  reporting=str(t.get('lemma') or '').casefold() in RULES['report_verbs'] and (bool(clauses) or any(d['relation']=='vmod' for d in incoming))
  f=dict(head=head,word=t['original'],lemma=t.get('lemma'),pos=t.get('pos'),subjects=subjects,complements=complements,clauses=clauses,grammatical_agent_candidates=agents,passive=passive,copular=copular,imperative_candidate=imperative,actor_established=False,business_precondition=None,scope_established=False,negation=[e for e in edges if e['relation']=='neg'],modals=[e for e in edges if e['relation']=='aux' and tokens[e['dependent']].get('pos')=='MD'],restrictors=restrictors,governing_operators=governing,clausal_governors=[d for d in incoming if d['relation'] in RULES['context_relations']],reporting=reporting,local_token_ids=sorted(local),warnings=[])
  if passive and not agents:f['warnings'].append(dict(code='passive_agent_unspecified',kind='unresolved_grammar_to_role'))
  if imperative:f['warnings'].append(dict(code='imperative_executor_unspecified',kind='unresolved_grammar_to_role'))
  if reporting:f['warnings'].append(dict(code='reporting_layers_review',kind='review_not_error'))
  features.append(f)
 return features

def warning_codes(feature,selected):
 codes=[w['code'] for w in feature['warnings']]
 if any(e['dependent'] not in selected for e in feature['subjects']+feature['complements']):codes.append('grammatical_arguments_not_in_label')
 if any(e['dependent'] not in selected for e in feature['clauses']):codes.append('attached_clause_not_in_label')
 if any(e['dependent'] not in selected for e in feature['negation']):codes.append('negation_context_not_in_label')
 if any(e['dependent'] not in selected for e in feature['modals']):codes.append('modality_context_not_in_label')
 if feature['restrictors']:codes.append('restrictor_scope_review')
 if any(e['index'] not in selected for e in feature['governing_operators']):codes.append('governing_operator_context')
 return sorted(set(codes))

def nearest_heads(indices,features,deps,tokens):
 direct=[f for f in features if f['head'] in indices]
 if direct:return direct
 graph={t['index']:set() for t in tokens}
 for d in deps:
  if d['governor'] in graph:graph[d['governor']].add(d['dependent']);graph[d['dependent']].add(d['governor'])
 start={t['index'] for t in tokens if t['index'] in indices and str(t.get('pos','')).startswith(('NN','JJ','VB'))} or set(indices)
 seen=set(start);front=set(start)
 for _ in range(3):
  front={n for i in front for n in graph.get(i,[]) if n not in seen};seen|=front
  found=[f for f in features if f['head'] in front]
  if found:return found
 return []
