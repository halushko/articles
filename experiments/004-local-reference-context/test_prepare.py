import json,unittest
from prepare import ROOT,build,make_window,span,restore_fragments
class PreparationTests(unittest.TestCase):
 def test_exact_windows_and_monotone_context(self):
  d=build()
  for target in d['targets']:
   previous=set()
   for mode in 'ABC':
    w=d['windows'][target['id']+'/'+mode];text=d['texts'][target['document_id']]
    self.assertEqual(''.join(f['text'] for f in w['fragments']),text[w['span']['char_start']:w['span']['char_end']])
    self.assertTrue(previous.issubset(w['sentence_ids']));previous=set(w['sentence_ids'])
    self.assertEqual(w['actual_previous'],{'A':0,'B':1,'C':2}[mode]);self.assertEqual(w['shortfall'],0)
 def test_paragraph_heading_and_document_start(self):
  text='First.\n\n## New heading\n\nSecond.\n\nThird.'
  sentences=[]
  for i,quote in enumerate(['First.','Second.','Third.']):
   a=text.index(quote);sentences.append(dict(id='demo:P'+str(i)+'-S01',document_id='demo',paragraph_id='demo:P'+str(i),text=quote,span=span(text,a,a+len(quote))))
  w=make_window(sentences,2,2,text,[])
  self.assertEqual(''.join(f['text'] for f in w['fragments']),text)
  self.assertIn('## New heading',w['fragments'][1]['text'])
  self.assertEqual(w['actual_previous'],2);self.assertTrue(w['crosses_paragraph_boundary'])
  w=make_window(sentences,0,2,text,[]);self.assertEqual(w['actual_previous'],0);self.assertEqual(w['shortfall'],2);self.assertEqual(w['text'],'First.')
 def test_no_history_annotation_or_foreign_context(self):
  d=build();self.assertEqual(len(d['requests']),12)
  self.assertEqual(len({json.dumps(q,sort_keys=True) for q in d['requests'].values()}),12)
  for name,q in d['requests'].items():
   self.assertEqual([m['role'] for m in q['messages']],['system','user'])
   u=json.loads(q['messages'][1]['content']);self.assertEqual(set(u),{'target_fragment_id','reference','fragments'})
   self.assertEqual(u['fragments'],[{k:f[k] for k in ['id','kind','text']} for f in d['windows'][name]['fragments']])
   self.assertLessEqual(sum(len(m['content'].encode()) for m in q['messages']),6000)
 def test_original_byte_positions_and_annotation_scope(self):
  d=build();records=[]
  records+=list(d['sentence_index'])
  for headings in d['headings'].values():
   for h in headings:
    doc=h['id'].split(':')[0];records.append(dict(document_id=doc,**h))
  for w in d['windows'].values():
   for f in w['fragments']:records.append(dict(document_id=w['document_id'],**f))
  for r in records:
   source=d['texts'][r['document_id']];p=r['span']
   self.assertEqual(source[p['char_start']:p['char_end']],r['text'])
   self.assertEqual(source.encode()[p['byte_start']:p['byte_end']],r['text'].encode())
  for c in d['candidates']:
   source=d['texts'][c['document_id']];p=c['reference_span']
   self.assertEqual(source[p['char_start']:p['char_end']],c['reference'])
   self.assertEqual(source.encode()[p['byte_start']:p['byte_end']],c['reference'].encode())
  annotations=json.loads((ROOT/'manual/agent-preliminary-v1.json').read_bytes())
  self.assertEqual(len(annotations['conditions']),12)
  for a in annotations['conditions']:
   ids={f['id'] for f in d['windows'][a['condition']]['fragments']}
   self.assertEqual(set(a['visible_fragment_ids']),ids)
   self.assertTrue(a['requires_human_verification']);self.assertTrue(a['not_gold'])
   for candidate in a['reference_review']['possible_antecedents']:
    self.assertTrue(set(candidate['fragment_ids']).issubset(ids))
 def test_restore_rejects_known_but_invisible_fragment(self):
  d=build();visible='internet-at-home:P003-S01'
  w=d['windows']['D01/B'];text=d['texts'][w['document_id']]
  restored=restore_fragments([visible],w,text)
  self.assertEqual(restored[0]['text'],w['fragments'][0]['text'])
  with self.assertRaises(ValueError):restore_fragments([visible],d['windows']['D01/A'],text)
  with self.assertRaises(ValueError):restore_fragments(['nonexistent'],w,text)
 def test_selection_uses_complete_sorted_candidates(self):
  d=build();selected=[];seen={t['sentence_id'] for t in d['targets'] if t['diagnostic']}
  for c in d['candidates']:
   if c['sentence_id'] not in seen:selected.append(c['id']);seen.add(c['sentence_id'])
   if len(selected)==2:break
  self.assertEqual(selected,[t['candidate_id'] for t in d['targets'] if not t['diagnostic']])
if __name__=='__main__':unittest.main(verbosity=2)
