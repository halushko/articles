"""Offline contract tests. No model inference."""
import json
import tempfile
import unittest
import io
from unittest.mock import patch
from run import extract_document
from pathlib import Path

from reader import build_request, validate_claims, verify_sources, new_run_directory


class ReaderTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).parent
        self.schema = json.loads((self.root / "protocol/claims.schema.json").read_text())
        self.claim = {key: None for key in self.schema["properties"]["claims"]["items"]["required"]}
        self.claim.update(quote="Лінія", unknowns=["participant"], ambiguities=[])

    def test_unicode_crlf_and_repeated_quotes(self):
        source = "🙂 Лінія\r\nЛінія".encode()
        result = validate_claims({"claims":[self.claim]}, source, self.schema)
        self.assertEqual(result["errors"], [])
        matches = result["links"][0]["matches"]
        self.assertEqual([match["start_char"] for match in matches], [2,9])
        self.assertEqual([match["start_byte"] for match in matches], [5,17])
        self.assertEqual([match["start_line"] for match in matches], [1,2])
        for match in matches:
            self.assertEqual(source[match["start_byte"]:match["end_byte"]].decode(), "Лінія")

    def test_no_whitespace_or_case_repair(self):
        self.claim["quote"] = "One line"
        result = validate_claims({"claims":[self.claim]}, b"One\nline", self.schema)
        self.assertTrue(any(error["kind"] == "quote_not_found" for error in result["errors"]))
        self.assertEqual(result["links"][0]["matches"], [])

    def test_schema_and_unknown_values(self):
        result = validate_claims({"claims":[self.claim]}, "Лінія".encode(), self.schema)
        self.assertEqual(result["errors"], [])
        bad = {**self.claim, "negation":"unknown"}
        result = validate_claims({"claims":[bad]}, "Лінія".encode(), self.schema)
        self.assertTrue(any(error["kind"] == "schema" for error in result["errors"]))
        result = validate_claims({"claims":[]}, b"Document", self.schema)
        self.assertTrue(result["errors"])

    def test_independent_document_requests(self):
        settings = json.loads((self.root / "protocol/settings.json").read_text())
        instruction = (self.root / "protocol/instruction.txt").read_text()
        first = build_request(b"Alpha document", instruction, self.schema, settings)
        second = build_request(b"Beta document", instruction, self.schema, settings)
        self.assertEqual(len(first["messages"]), 2)
        self.assertEqual(len(second["messages"]), 2)
        self.assertEqual(second["messages"][1]["content"], "Beta document")
        self.assertNotIn("Alpha document", json.dumps(second))
        self.assertEqual(second["format"], self.schema)

    def test_malformed_response_is_preserved_without_retry(self):
        settings = json.loads((self.root / "protocol/settings.json").read_bytes())
        manifest = verify_sources(self.root)
        class FakeResponse(io.BytesIO):
            status = 200
            headers = {"Content-Type":"application/json"}
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory)
            with patch("run.urlopen", return_value=FakeResponse(b"malformed JSON")) as request:
                result = extract_document(run, manifest["documents"][0], self.root, settings,
                    (self.root / "protocol/instruction.txt").read_text(), self.schema, "http://localhost")
            self.assertEqual(request.call_count, 1)
            self.assertFalse(result["passed"])
            saved = run / Path(manifest["documents"][0]["path"]).stem
            self.assertEqual((saved / "response.body").read_bytes(), b"malformed JSON")
            self.assertTrue((saved / "request.body").exists())
            self.assertTrue(json.loads((saved / "validation.json").read_bytes())["errors"])

    def test_source_bytes_and_append_only_directories(self):
        verify_sources(self.root)
        with tempfile.TemporaryDirectory() as directory:
            first = new_run_directory(Path(directory))
            second = new_run_directory(Path(directory))
            self.assertNotEqual(first,second)
            self.assertTrue(first.is_dir())
            self.assertTrue(second.is_dir())


if __name__ == "__main__":
    unittest.main(verbosity=2)
