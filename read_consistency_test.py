"""Consistent read projections across concurrent reset."""
import os
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import storage
import v0


class ConsistentReadTest(unittest.TestCase):
    def test_reset_during_projection_returns_previous_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = os.path.join(directory, "snapshot.sqlite")
            with sqlite3.connect(filename) as setup:
                setup.execute("PRAGMA journal_mode=WAL")
                storage.initialize(setup)
                storage.save(setup, "qualifications", {"id":"q", "state":"qualified"})
                storage.save(setup, "applications", {"id":"a","state":"in_review",
                             "subscriberId":"s","qualificationId":"q"})
            db = sqlite3.connect(filename)
            original = storage.all_records
            reset = False
            def list_and_reset(connection, kind):
                nonlocal reset
                records = original(connection, kind)
                if kind == "applications" and not reset:
                    reset = True
                    with sqlite3.connect(filename) as writer:
                        writer.execute("DELETE FROM v0_applications")
                        writer.execute("DELETE FROM v0_qualifications")
                return records
            try:
                with db, patch.object(storage, "all_records", list_and_reset):
                    code, result = v0.Service(db, {"X-Demo-Role":"operator"}).execute("GET", "/applications", None)
                self.assertEqual(code, 200)
                self.assertEqual(result[0]["qualification"]["id"], "q")
            finally:
                db.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
