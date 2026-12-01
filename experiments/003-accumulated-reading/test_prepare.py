"""Offline Experiment 003 checks. No inference."""
import unittest
from pathlib import Path
from prepare import build, choose_context

class PreparationTest(unittest.TestCase):
    def test_blind_repetition_and_no_prior_answers(self):
        data=build()
        for target in data["targets"]:
            identifier=target["id"]
            self.assertEqual(data["requests"]["A/"+identifier],data["requests"]["B/"+identifier])
            for mode in ("A","B","C"):
                request=data["requests"][mode+"/"+identifier]
                self.assertEqual(len(request["messages"]),2)
                self.assertEqual(request["messages"][0]["content"],data["requests"]["A/"+identifier]["messages"][0]["content"])
                self.assertNotIn("previous answer",request["messages"][1]["content"].lower())

    def test_quote_positions_and_other_sources(self):
        data=build()
        for record in data["memory"]:
            source=data["texts"][record["source"]["document_id"]]
            position=record["source"]["span"]
            self.assertEqual(source[position["char_start"]:position["char_end"]],record["quote"])
            self.assertIsNone(record["reader_interpretation"])
        for target in data["targets"]:
            packet=data["contexts"][target["id"]]
            for selected in packet["selected"]:
                self.assertNotEqual(selected["document_id"],target["document_id"])

    def test_empty_context_is_not_repaired(self):
        data=build()
        target={**data["targets"][0],"text":"zzuniquealpha zzuniquebeta","local_context":{"text":""}}
        packet=choose_context(target,data["memory"],data["metadata"],data["selection"],data["stopwords"])
        self.assertEqual(packet["selected"],[])
        self.assertEqual(packet["reason"],"no_eligible_lexical_candidates")

    def test_budgets_and_repeatable_context(self):
        data=build()
        again=build()
        self.assertEqual(data["contexts"],again["contexts"])
        for name,request in data["requests"].items():
            size=sum(len(message["content"].encode()) for message in request["messages"])
            self.assertLessEqual(size,data["selection"]["max_input_utf8_bytes"])
        for packet in data["contexts"].values():
            self.assertLessEqual(packet["rendered_utf8_bytes"],data["selection"]["max_context_utf8_bytes"])


if __name__=="__main__":
    unittest.main(verbosity=2)
