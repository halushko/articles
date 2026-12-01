import json,unittest
from pilot import ROOT,build,source_map,validate
class ValidationTest(unittest.TestCase):
 def setUp(self):
  self.data=build();self.target=self.data['targets'][0];self.schema=json.loads((ROOT/'protocol/reading.schema.json').read_bytes());self.sources=source_map(self.target,'A',self.data)
 def claim(self,evidence):
  return dict(participant=None,action=None,object=None,condition=None,result=None,negation=None,modality=None,reference_resolutions=[],evidence=evidence,alternatives=[],open_questions=[])
 def check(self,claims): return validate({'claims':claims},self.schema,self.sources,self.data['texts'],self.target)
 def test_exact_quote_links_original_bytes(self):
  result=self.check([self.claim([dict(source_id=self.target['source_id'],quote=self.target['text'])])]);self.assertEqual(result['errors'],[]);self.assertEqual(result['links'][0]['matches'][0]['byte_start'],self.target['span']['byte_start'])
 def test_unknown_id_and_context_only_rejected(self):
  result=self.check([self.claim([dict(source_id='not-supplied',quote=self.target['text'])])]);self.assertEqual({e['kind'] for e in result['errors']},{'unknown_source_id','missing_exact_target_evidence'})
  result=self.check([self.claim([dict(source_id=self.target['local_context']['source_id'],quote=self.target['text'])])]);self.assertIn('missing_exact_target_evidence',{e['kind'] for e in result['errors']})
 def test_whitespace_rewrite_rejected(self):
  result=self.check([self.claim([dict(source_id=self.target['source_id'],quote=self.target['text'].replace('\n',' '))])]);self.assertIn('quote_not_in_declared_fragment',{e['kind'] for e in result['errors']})
 def test_empty_valid_and_no_additional_source_leakage(self):
  self.assertEqual(self.check([])['errors'],[])
  c=source_map(self.target,'C',self.data);self.assertGreater(len(c),len(self.sources))
  self.assertNotIn('connection-catch-up:P006-S01',self.sources)
if __name__=='__main__':unittest.main(verbosity=2)
