import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from tuples import decode_row, encode_row


class TestTuples(unittest.TestCase):
    def test_int(self):
        data = encode_row(["INT"], [42])
        self.assertEqual(decode_row(["INT"], data), [42])

    def test_negative_int(self):
        data = encode_row(["INT"], [-1])
        self.assertEqual(decode_row(["INT"], data), [-1])

    def test_bool(self):
        self.assertEqual(decode_row(["BOOL"], encode_row(["BOOL"], [True])), [True])
        self.assertEqual(decode_row(["BOOL"], encode_row(["BOOL"], [False])), [False])

    def test_text(self):
        data = encode_row(["TEXT"], ["hello"])
        self.assertEqual(decode_row(["TEXT"], data), ["hello"])

    def test_text_unicode(self):
        data = encode_row(["TEXT"], ["привет 🙂"])
        self.assertEqual(decode_row(["TEXT"], data), ["привет 🙂"])

    def test_mixed(self):
        types = ["INT", "TEXT", "BOOL"]
        values = [7, "x", True]
        self.assertEqual(decode_row(types, encode_row(types, values)), values)

    def test_int_out_of_range(self):
        with self.assertRaises(ValueError):
            encode_row(["INT"], [2 ** 40])

    def test_wrong_arity(self):
        with self.assertRaises(ValueError):
            encode_row(["INT", "INT"], [1])


if __name__ == "__main__":
    unittest.main()
