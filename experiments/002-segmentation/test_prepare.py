"""Offline preparation checks. No Ollama requests."""
import json
import unittest
from pathlib import Path

from prepare import prepare, align_span

ROOT = Path(__file__).resolve().parent


class PreparationTest(unittest.TestCase):
    def test_source_alignment(self):
        bundle = prepare(write=False)
        text = (ROOT / "source/starting-service.md").read_bytes().decode()
        for segment in bundle["segments"]:
            span = segment["span"]
            self.assertEqual(text[span["char_start"]:span["char_end"]], segment["text"])
            raw = text.encode()[span["byte_start"]:span["byte_end"]]
            self.assertEqual(raw.decode(), segment["text"])
        for sentence in bundle["sentences"]:
            parent = next(p for p in bundle["paragraphs"] if p["id"] == sentence["paragraph_id"])
            self.assertGreaterEqual(sentence["span"]["char_start"],parent["span"]["char_start"])
            self.assertLessEqual(sentence["span"]["char_end"],parent["span"]["char_end"])

    def test_sentence_positions_are_not_parent_positions(self):
        bundle = prepare(write=False)
        candidates = [s for s in bundle["sentences"] if s["sentence_count_in_paragraph"] > 1]
        self.assertTrue(candidates)
        for sentence in candidates:
            self.assertNotEqual(sentence["span"],sentence["paragraph_span"])

    def test_repeated_text_alignment_uses_cursor(self):
        text = "Same. Same."
        first = align_span(text,"Same.",0,len(text))
        second = align_span(text,"Same.",first["char_end"],len(text))
        self.assertEqual(first["char_start"],0)
        self.assertEqual(second["char_start"],6)

    def test_modes_keep_schema_model_and_parameters(self):
        bundle = prepare(write=False)
        settings = json.loads((ROOT / "protocol/settings.json").read_bytes())
        schema = json.loads((ROOT / "protocol/claims.schema.json").read_bytes())
        for item in bundle["requests"]:
            request = item["request"]
            self.assertEqual(request["options"], settings["options"])
            self.assertEqual(request["model"], settings["model"])
            self.assertEqual(request["format"],schema)
            self.assertEqual(request["think"],settings["think"])
            self.assertEqual(len(request["messages"]),2)
            content = request["messages"][1]["content"]
            target = content.split("<<<TARGET>>>\n",1)[1].split("\n<<<END_TARGET>>>",1)[0]
            self.assertEqual(target,item["target_text"])
            if item["mode"]=="sentence":
                context = content.split("<<<CONTEXT>>>\n",1)[1].split("\n<<<END_CONTEXT>>>",1)[0]
                self.assertIn(item["target_text"],context)
            else:
                self.assertNotIn("<<<CONTEXT>>>",content)


if __name__ == "__main__":
    unittest.main(verbosity=2)
