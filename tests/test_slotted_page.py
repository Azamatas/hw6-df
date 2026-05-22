import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from slotted_page import SlottedPage


class TestSlottedPage(unittest.TestCase):
    def test_insert_and_get(self):
        p = SlottedPage.new(0)
        slot = p.insert(b"hello")
        self.assertEqual(slot, 0)
        self.assertEqual(p.get(0), b"hello")

    def test_delete_tombstones(self):
        p = SlottedPage.new(0)
        p.insert(b"hello")
        self.assertTrue(p.delete(0))
        self.assertIsNone(p.get(0))

    def test_iter_skips_tombstones(self):
        p = SlottedPage.new(0)
        p.insert(b"a")
        p.insert(b"b")
        p.insert(b"c")
        p.delete(1)
        self.assertEqual(list(p.iter_tuples()), [(0, b"a"), (2, b"c")])

    def test_update_inplace(self):
        p = SlottedPage.new(0)
        p.insert(b"hello")
        self.assertTrue(p.update(0, b"world"))
        self.assertEqual(p.get(0), b"world")

    def test_update_grow(self):
        p = SlottedPage.new(0)
        p.insert(b"hi")
        self.assertTrue(p.update(0, b"hello world"))
        self.assertEqual(p.get(0), b"hello world")

    def test_full_page_returns_none(self):
        p = SlottedPage.new(0)
        big = b"x" * 4000
        self.assertIsNotNone(p.insert(big))
        self.assertIsNone(p.insert(big))

    def test_roundtrip_bytes(self):
        p = SlottedPage.new(7)
        p.insert(b"data")
        raw = p.to_bytes()
        q = SlottedPage(raw)
        self.assertEqual(q.page_id, 7)
        self.assertEqual(q.get(0), b"data")


if __name__ == "__main__":
    unittest.main()
