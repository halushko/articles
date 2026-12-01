import json,unittest
from run_pilot import ROOT,build,validate,check_request
class RunnerValidationTests(unittest.TestCase):
 def setUp(self):
  self.d=build();self.q=self.d['requests']['D01/B'];self.w=self.d['windows']['D01/B'];self.text=self.d['texts'][self.w['document_id']]
 def payload(self,identifier):
  return dict(reference='It',possible_antecedents=[dict(reading='synthetic test reading, not an experimental answer',fragment_ids=[identifier])],resolution='resolved',explanation='Synthetic validation fixture.',assertion_interpretation=dict(status='insufficient_context',summary=None),remaining_uncertainty=[])
 def test_visible_restored_exactly(self):
  p=self.payload('internet-at-home:P003-S01');r=validate(p,self.q,self.w,self.text);self.assertEqual(r['errors'],[])
  self.assertEqual(r['restored_fragments'][0]['text'],self.w['fragments'][0]['text']);self.assertFalse(r['semantics_reviewed'])
 def test_known_but_not_supplied_rejected(self):
  p=self.payload('internet-at-home:P003-S01');r=validate(p,self.d['requests']['D01/A'],self.d['windows']['D01/A'],self.text)
  self.assertIn('fragment_not_in_this_request',{e['kind'] for e in r['errors']})
 def test_schema_echo_duplicate_and_gap(self):
  p=self.payload('internet-at-home:P003-S01');p['reference']='that';p['possible_antecedents'][0]['fragment_ids']*=2
  r=validate(p,self.q,self.w,self.text);self.assertFalse(r['schema_valid']);self.assertFalse(r['reference_matches'])
  gap=self.w['fragments'][1]['id'];r=validate(self.payload(gap),self.q,self.w,self.text)
  self.assertEqual(r['errors'],[]);self.assertTrue(r['restored_fragments'][0]['whitespace_only']);self.assertFalse(r['semantics_reviewed'])
 def test_parameter_change_stops(self):
  check_request(self.q,self.d['settings']);q={**self.q,'options':{**self.q['options'],'num_gpu':1}}
  with self.assertRaises(ValueError):check_request(q,self.d['settings'])
if __name__=='__main__':unittest.main(verbosity=2)
