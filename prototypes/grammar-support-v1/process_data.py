#!/usr/bin/env python3
"""Derive grammar support from a fixed PCFG run and unchanged saved reader text."""
import json,re
from pathlib import Path
from support import utf16_to_char,align_tokens,grammar_features,nearest_heads,warning_codes
ROOT=Path(__file__).resolve().parent

def read(path):return json.loads(path.read_bytes())
def write(path,value):
 content=(json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode();path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():assert path.read_bytes()==content,'Refusing to overwrite changed derivation: '+str(path)
 else:
  with path.open('xb') as f:f.write(content)
def original_span(text,a,b):return dict(char_start=a,char_end=b,byte_start=len(text[:a].encode()),byte_end=len(text[:b].encode()),line_start=text.count('\n',0,a)+1,line_end=text.count('\n',0,max(a,b-1))+1)
def enrich_tokens(record,original,base):
 for token in record.get('tokens',[]):
  a=utf16_to_char(record['text'],token['begin_utf16']);b=utf16_to_char(record['text'],token['end_utf16']);literal=record['text'][a:b]
  assert literal==token['original'],(record['id'],token,literal)
  token['relative_char_start']=a;token['relative_char_end']=b;token['source_span']=original_span(original,base+a,base+b);assert original[base+a:base+b]==literal
 return record

def frame_evidence(feature,sentence,source):
 f={**feature};tokens={t['index']:t for t in sentence['tokens']}
 nodes=[n for n in sentence.get('constituents',[]) if n['label'].split('-')[0] in ['S','SBAR','SQ','SINV'] and n['begin_token']<=feature['head']-1<n['end_token']]
 if nodes:
  node=min(nodes,key=lambda n:n['end_token']-n['begin_token']);a=tokens[node['begin_token']+1]['source_span']['char_start'];b=tokens[node['end_token']]['source_span']['char_end'];f['containing_clause']=dict(label=node['label'],span=original_span(source,a,b),text=source[a:b])
 else:f['containing_clause']=None
 f['linked_source_tokens']=[dict(index=i,text=tokens[i]['original'],pos=tokens[i]['pos'],span=tokens[i]['source_span']) for i in sorted({feature['head']}|{e['dependent'] for name in ['subjects','complements','clauses','negation','modals'] for e in feature[name]}|{e['index'] for name in ['restrictors','governing_operators'] for e in feature[name]})]
 return f

def clean_words(record):
 tokens=list(record.get('tokens',[]));raw=record['text']
 if re.match(r'^\s*[-*•]\s+',raw) and tokens:tokens=tokens[1:]
 if re.match(r'^\s*\d+[.)]\s+',raw) and len(tokens)>1:tokens=tokens[2:]
 if len(tokens)>=2 and tokens[0]['word'] in ['"','``',"'",'`'] and tokens[-1]['word'] in ['"',"''","'",'`']:tokens=tokens[1:-1]
 return [t['word'] for t in tokens]

def main():
 source=(ROOT/'source/front-desk.md').read_text();inputs=read(ROOT/'inputs/sentences.json');byid={s['id']:s for s in inputs};expression_inputs=read(ROOT/'inputs/reader-expressions.json');raw=[json.loads(l) for l in (ROOT/'results/parser/raw.jsonl').read_text().splitlines()]
 records={r['id']:r for r in raw};sentences=[]
 for inp in inputs:
  record=records[inp['id']];assert record['text']==inp['text'];record['source_span']=inp['span'];record['paragraph_id']=inp['paragraph_id'];enrich_tokens(record,source,inp['span']['char_start']);record['grammatical_features']=grammar_features(record) if not record.get('error') else []
  record['grammar_support']=[frame_evidence(f,record,source) for f in record['grammatical_features']];sentences.append(record)
 bysent={s['id']:s for s in sentences};rows=[];covered={s['id']:set() for s in sentences}
 for item in expression_inputs:
  raw_expression=item['raw_expression'];tokenized=records[item['id']];row=dict(**item,reader_tokens=tokenized.get('tokens',[]),candidates=[],warnings=[],semantic_status='unassessed; agent review separate',short_label_can_be_correct=True)
  if re.fullmatch(r'\s*(?:none|no actions(?: are described)?)\s*[.!]?\s*',raw_expression,re.I):row['mapping_status']='no_proposal_marker';rows.append(row);continue
  for s in sentences:
   if s['paragraph_id']!=item['paragraph_id'] or s.get('error'):continue
   candidate_alignments=align_tokens(clean_words(tokenized),s['tokens'])
   for alignment in candidate_alignments:
    indices=set(alignment['indices']);a=min(s['tokens'][i-1]['source_span']['char_start'] for i in indices);b=max(s['tokens'][i-1]['source_span']['char_end'] for i in indices)
    # Exact is an additional literal property, never a rewritten model expression.
    literal=source[a:b];method='exact_original' if literal==raw_expression else alignment['method'];heads=nearest_heads(indices,s['grammatical_features'],s['dependencies'],s['tokens']);frames=[frame_evidence(f,s,source) for f in heads]
    codes=sorted({code for f in heads for code in warning_codes(f,indices)})
    if not any(f['head'] in indices for f in heads):codes.append('label_does_not_include_predicate')
    if not heads:codes.append('predicate_link_unresolved')
    if alignment['overflow']:codes.append('alignment_search_limit')
    row['candidates'].append(dict(sentence_id=s['id'],alignment=method,source_token_ids=alignment['indices'],source_envelope=literal,source_span=original_span(source,a,b),contains_gaps='ordered_gaps' in alignment['method'],frames=frames,warnings=sorted(set(codes)),scope_or_actor_semantically_established=False))
    for f in heads:covered[s['id']].add(f['head']);covered[s['id']].update(e['index'] for e in f['governing_operators']);covered[s['id']].update(e['dependent'] for e in f['clauses'])
  if row['candidates']:
   row['mapping_status']='exact_or_derived_candidates'
   if len({c['sentence_id'] for c in row['candidates']})>1:row['warnings'].append('multiple_sentence_candidates')
   if any(c['alignment']!='exact_original' for c in row['candidates']):row['warnings'].append('surface_or_word_form_derivation')
  else:row['mapping_status']='unmapped';row['warnings'].append('no_source_alignment')
  rows.append(row)
 audit=[]
 for s in sentences:
  features=s['grammatical_features'];sensitive=[f for f in features if f['negation'] or f['modals'] or f['clauses'] or f['governing_operators'] or f['restrictors'] or f['passive'] or f['imperative_candidate'] or f['reporting']]
  signals=[t for t in s.get('tokens',[]) if str(t.get('lemma') or t['word']).casefold() in ['not',"n't",'only','never','avoid']]
  warnings=[]
  if s.get('error'):warnings.append('parse_error')
  if s.get('tree','').startswith('(X '):warnings.append('flat_fallback_tree')
  unrepresented=[f['head'] for f in sensitive if f['head'] not in covered[s['id']]]
  if unrepresented:warnings.append('sensitive_source_structure_without_linked_proposal')
  if signals:warnings.append('lexical_signals_require_scope_review')
  audit.append(dict(sentence_id=s['id'],text=s['text'],source_span=s['source_span'],linked_expression_ids=[r['id'] for r in rows if any(c['sentence_id']==s['id'] for c in r['candidates'])],unrepresented_sensitive_heads=unrepresented,lexical_signals=[dict(index=t['index'],text=t['original'],span=t['source_span']) for t in signals],warnings=warnings,not_a_semantic_omission_verdict=True))
 write(ROOT/'results/sentences.json',sentences);write(ROOT/'results/expressions.json',rows);write(ROOT/'results/source-audit.json',audit)
 write(ROOT/'results/summary.json',dict(source_sentences=len(sentences),source_parse_errors=sum(bool(s.get('error')) for s in sentences),reader_lines=len(rows),mapped_lines=sum(bool(r['candidates']) for r in rows),no_proposal_markers=sum(r['mapping_status']=='no_proposal_marker' for r in rows),unmapped_lines=sum(r['mapping_status']=='unmapped' for r in rows),source_sentences_with_audit_flags=sum(bool(a['warnings']) for a in audit),llm_calls=0))
 print(json.dumps(read(ROOT/'results/summary.json'),indent=2))
if __name__=='__main__':main()
