"""Offline pilot validation tests. No model inference."""
import unittest

from pilot import validate_target, aggregate


class PilotTest(unittest.TestCase):
    def test_target_and_context_only_quotes(self):
        source = "First.\nSecond.".encode()
        schema = {"type":"object","properties":{"claims":{"type":"array"}},"required":["claims"]}
        result = validate_target({"claims":[{"quote":"First."},{"quote":"Second."}]},
                                 source,schema,{"char_start":7,"char_end":14})
        self.assertEqual(result["exact_source_count"],2)
        self.assertEqual(result["exact_target_count"],1)
        self.assertTrue(any(e["kind"]=="quote_outside_target" for e in result["errors"]))
        self.assertEqual(result["links"][1]["target_matches"][0]["start_byte"],7)

    def test_group_sums_preserve_missing_metrics(self):
        rows = [
            {"mode":"paragraph","wall_seconds":2.0,"input_tokens":10,"output_tokens":5,
             "claim_count":2,"exact_target_count":1,"json_valid":True,"schema_valid":True,"passed":False},
            {"mode":"sentence","wall_seconds":3.0,"input_tokens":None,"output_tokens":None,
             "claim_count":0,"exact_target_count":0,"json_valid":False,"schema_valid":False,"passed":False},
        ]
        result = aggregate(rows)
        self.assertEqual(result["paragraph"]["known_input_tokens_sum"],10)
        self.assertEqual(result["sentence"]["missing_token_metrics_requests"],1)


if __name__=="__main__":
    unittest.main(verbosity=2)
