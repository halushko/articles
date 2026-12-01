import unittest,time
from core import load_corpus,parse_expressions,build_registry,choose_followups,reference_window,exact_search,can_start,make_request,RULES
class CoreTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.c=load_corpus()
 def test_source_positions_and_primary_budget(self):
  c=self.c;self.assertEqual(len(c['documents']),9);self.assertEqual(len(c['primary']),16)
  for block in c['blocks']+c['sentences']:
   text=c['texts'][block['document_id']];s=block['span'];self.assertEqual(text[s['char_start']:s['char_end']],block['text']);self.assertEqual(text.encode()[s['byte_start']:s['byte_end']],block['text'].encode())
  self.assertLessEqual(len(c['primary'])+RULES['max_followups'],RULES['max_requests'])
 def test_exact_alignment_abstention_and_unmatched(self):
  p=next(p for p in self.c['main_paragraphs'] if 'Take the request' in p['text'])
  r=parse_expressions('- Take the request',p,self.c);self.assertEqual(len(r['matched']),1)
  self.assertEqual(r['matched'][0]['expression'],'Take the request')
  self.assertEqual(parse_expressions('No actions are described.',p,self.c)['matched'],[])
  self.assertTrue(parse_expressions('Not enough information',p,self.c)['insufficiency'])
  self.assertTrue(parse_expressions('Take a request',p,self.c)['unmatched'])
 def test_routes_are_literal_and_document_bounded(self):
  c=self.c;hits=exact_search('next shift',c,'front-desk',None);self.assertTrue(hits);self.assertNotEqual(hits[0]['document_id'],'front-desk')
  for hit in hits:self.assertIn('next shift',hit['text'])
  sentence=next(s for s in c['sentences'] if s['document_id']=='front-desk' and 'leaving it' in s['text'])
  w=reference_window(sentence,c);self.assertEqual(w['text'],c['texts']['front-desk'][w['span']['char_start']:w['span']['char_end']]);self.assertEqual(len(w['sentence_ids']),3)
 def test_registry_states_selection_and_no_acceptance(self):
  c=self.c;p=c['main_paragraphs'][0];records=[dict(task_id='test-mentions',kind='mentions',paragraph_id=p['id'],answer='next shift',errors=[]),dict(task_id='test-actions',kind='actions',paragraph_id=p['id'],answer='Not enough information',errors=[]),dict(task_id='test-error',kind='actions',paragraph_id=p['id'],answer=None,errors=['fixture'])]
  state=build_registry(records,c);types={i['type'] for i in state['issues']}
  self.assertTrue({'object_description_unknown','reference_unbound','reader_reported_insufficiency','technical_error'}.issubset(types))
  selected=choose_followups(state,c);self.assertLessEqual(len(selected),3);self.assertEqual({i['route'] for i in selected},{'reference','object'})
  self.assertTrue(all(not m['description_established'] for m in state['mentions']))
 def test_budget_and_plain_interface(self):
  self.assertFalse(can_start(24,time.monotonic()+100));self.assertFalse(can_start(0,time.monotonic()+5));self.assertTrue(can_start(0,time.monotonic()+100))
  task=self.c['primary'][0];q=make_request(task);self.assertNotIn('format',q);self.assertEqual(len(q['messages']),2);self.assertEqual(q['messages'][1]['content'],task['text']+'\n\n'+task['question'])
if __name__=='__main__':unittest.main(verbosity=2)
