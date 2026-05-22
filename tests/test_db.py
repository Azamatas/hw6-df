import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from db import DB


class TestDB(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.tmp.close()
        os.unlink(self.tmp.name)
        self.path = self.tmp.name

    def tearDown(self):
        if os.path.exists(self.path):
            os.unlink(self.path)

    def _open(self):
        return DB(self.path)

    def test_create_and_select_empty(self):
        with self._open() as db:
            db.create_table("t", [("id", "INT")])
            self.assertEqual(db.select("t"), [])

    def test_insert_and_select(self):
        with self._open() as db:
            db.create_table("t", [("id", "INT"), ("name", "TEXT")])
            db.insert("t", {"id": 1, "name": "a"})
            db.insert("t", {"id": 2, "name": "b"})
            rows = db.select("t")
            self.assertEqual(len(rows), 2)
            self.assertIn({"id": 1, "name": "a"}, rows)

    def test_where(self):
        with self._open() as db:
            db.create_table("t", [("id", "INT"), ("name", "TEXT")])
            db.insert("t", {"id": 1, "name": "a"})
            db.insert("t", {"id": 2, "name": "b"})
            self.assertEqual(db.select("t", where={"id": 2}), [{"id": 2, "name": "b"}])

    def test_update_inplace(self):
        with self._open() as db:
            db.create_table("t", [("id", "INT"), ("name", "TEXT")])
            db.insert("t", {"id": 1, "name": "alice"})
            db.update("t", {"name": "bob"}, where={"id": 1})
            self.assertEqual(db.select("t"), [{"id": 1, "name": "bob"}])

    def test_update_grow(self):
        with self._open() as db:
            db.create_table("t", [("id", "INT"), ("name", "TEXT")])
            db.insert("t", {"id": 1, "name": "a"})
            db.update("t", {"name": "a-much-longer-string"}, where={"id": 1})
            self.assertEqual(db.select("t"), [{"id": 1, "name": "a-much-longer-string"}])

    def test_delete(self):
        with self._open() as db:
            db.create_table("t", [("id", "INT")])
            db.insert("t", {"id": 1})
            db.insert("t", {"id": 2})
            db.delete("t", where={"id": 1})
            self.assertEqual(db.select("t"), [{"id": 2}])

    def test_persistence(self):
        with self._open() as db:
            db.create_table("t", [("id", "INT"), ("name", "TEXT")])
            db.insert("t", {"id": 1, "name": "x"})
        with self._open() as db2:
            self.assertEqual(db2.select("t"), [{"id": 1, "name": "x"}])

    def test_types(self):
        with self._open() as db:
            db.create_table("t", [("i", "INT"), ("s", "TEXT"), ("b", "BOOL")])
            db.insert("t", {"i": -42, "s": "привет", "b": True})
            rows = db.select("t")
            self.assertEqual(rows, [{"i": -42, "s": "привет", "b": True}])

    def test_unknown_table(self):
        with self._open() as db:
            with self.assertRaises(ValueError):
                db.select("nope")

    def test_unknown_column(self):
        with self._open() as db:
            db.create_table("t", [("id", "INT")])
            with self.assertRaises(ValueError):
                db.select("t", where={"missing": 1})


if __name__ == "__main__":
    unittest.main()
