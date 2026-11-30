"""Resource transaction regression. Set component paths on PYTHONPATH."""
import os
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor

import inventory
import storage


class ResourceTest(unittest.TestCase):
    def test_concurrent_last_ipv4(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = os.path.join(directory, "pool.sqlite")
            with sqlite3.connect(filename) as db:
                storage.initialize(db)
                db.execute("DELETE FROM v0_ipv4 WHERE address != '192.0.2.10'")
            def attempt(identifier):
                db = sqlite3.connect(filename)
                try:
                    with db:
                        db.execute("BEGIN IMMEDIATE")
                        value = storage.new("inventory", orderId=identifier)
                        inventory.activate(db, {"id":identifier,"ipv4":True}, value, "confirmed")
                        return value
                finally:
                    db.close()
            with ThreadPoolExecutor(max_workers=2) as executor:
                results = list(executor.map(attempt, ["order-a","order-b"]))
            self.assertEqual(sorted(result["state"] for result in results), ["active", "partial"])
            self.assertEqual(sum(result["ipv4"]["address"] is not None for result in results), 1)
            with sqlite3.connect(filename) as db:
                self.assertEqual(db.execute("SELECT count(*) FROM v0_ipv4 WHERE order_id IS NOT NULL").fetchone()[0], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
