import unittest
from support import utf16_to_char,grammar_features,align_tokens,warning_codes

def fixture(words,pos,lemmas,deps):
 return dict(tokens=[dict(index=i+1,word=w,original=w,pos=p,lemma=l) for i,(w,p,l) in enumerate(zip(words,pos,lemmas))],dependencies=[dict(relation=r,governor=g,dependent=d) for r,g,d in deps],constituents=[],error=None)
class SupportTests(unittest.TestCase):
 def test_utf16_is_not_utf8_or_python_offset(self):
  text='A😀é';self.assertEqual(utf16_to_char(text,3),2);self.assertEqual(len(text[:2].encode()),5)
  with self.assertRaises(ValueError):utf16_to_char(text,2)
 def test_passive_subject_is_not_an_agent(self):
  s=fixture(['Records','are','checked'],['NNS','VBP','VBN'],['record','be','check'],[('root',0,3),('nsubjpass',3,1),('auxpass',3,2)])
  f=grammar_features(s);self.assertTrue(f[0]['passive']);self.assertFalse(f[0]['actor_established']);self.assertTrue(any(w['code']=='passive_agent_unspecified' for w in f[0]['warnings']))
 def test_guard_attachment_not_word_alone(self):
  s=fixture(['Avoid','sending','only','copies'],['VB','VBG','RB','NNS'],['avoid','send','only','copy'],[('root',0,1),('xcomp',1,2),('advmod',2,3),('dobj',2,4)])
  f=grammar_features(s);send=next(p for p in f if p['head']==2);self.assertTrue(any(x['index']==1 for x in send['governing_operators']))
  codes=warning_codes(send,{2,4});self.assertIn('governing_operator_context',codes);self.assertIn('restrictor_scope_review',codes)
  self.assertFalse(send['scope_established'])
 def test_temporal_clause_is_not_business_precondition(self):
  s=fixture(['Write','when','ready'],['VB','WRB','JJ'],['write','when','ready'],[('root',0,1),('advcl',1,3),('advmod',3,2)])
  f=grammar_features(s)[0];self.assertTrue(f['clauses']);self.assertIsNone(f['business_precondition'])
 def test_case_lemma_and_gaps_remain_derivative(self):
  source=fixture(['Avoid','agreeing','a','plan'],['VB','VBG','DT','NN'],['avoid','agree','a','plan'],[('root',0,1),('xcomp',1,2)])
  aligned=align_tokens(['Agree','a','plan'],source['tokens']);self.assertTrue(aligned);self.assertIn('lemma',aligned[0]['method']);self.assertEqual(aligned[0]['indices'],[2,3,4])
 def test_nominal_copular_state_and_nested_reporting(self):
  s=fixture(['Records','are','available'],['NNS','VBP','JJ'],['record','be','available'],[('root',0,3),('nsubj',3,1),('cop',3,2)])
  f=grammar_features(s)[0];self.assertTrue(f['copular']);self.assertFalse(f['actor_established'])
  s=fixture(['They','say','people','leave'],['PRP','VBP','NNS','VBP'],['they','say','people','leave'],[('root',0,2),('nsubj',2,1),('ccomp',2,4),('nsubj',4,3)])
  f=next(f for f in grammar_features(s) if f['head']==2);self.assertTrue(f['reporting']);self.assertEqual(f['subjects'][0]['dependent'],1);self.assertEqual(f['clauses'][0]['dependent'],4)
if __name__=='__main__':unittest.main(verbosity=2)
