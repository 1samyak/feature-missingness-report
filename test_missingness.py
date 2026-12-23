import unittest
from missingness import report


class TestMissingness(unittest.TestCase):
    def test_reasons(self):
        data = [{}, {"a": None}, {"a": "  "}, {"a": float("nan")}, {"a": 0}]
        result = report(data, ["a"])["features"]["a"]
        self.assertEqual(result, {"missing": 4, "rate": 0.8, "absent": 1,
                                  "null": 1, "blank": 1, "nan": 1})

    def test_patterns_and_complete_rows(self):
        rows = [{"a": 1, "b": False}, {"a": None, "b": ""}, {"a": 0}]
        result = report(rows, ["a", "b"])
        self.assertEqual(result["complete_rows"], 1)
        self.assertEqual(sum(p["rows"] for p in result["patterns"]), 3)
        self.assertIn({"missing_features": ["a", "b"], "rows": 1}, result["patterns"])

    def test_options_preserve_values(self):
        result = report([{"a": " ", "b": float("nan")}], ["a", "b"],
                        blank_is_missing=False, nan_is_missing=False)
        self.assertEqual(result["complete_rows"], 1)

    def test_empty_rows(self):
        result = report([], ["a"])
        self.assertEqual(result["rows"], 0)
        self.assertIsNone(result["features"]["a"]["rate"])
        self.assertEqual(result["patterns"], [])

    def test_wrong_shape(self):
        with self.assertRaises(TypeError):
            report([1], ["a"])
        with self.assertRaises(ValueError):
            report([], ["a", "a"])

    def test_generator(self):
        result = report(({"a": x} for x in [None, False, 0]), ["a"])
        self.assertEqual(result["features"]["a"]["missing"], 1)

    def test_ignores_unselected_columns(self):
        result = report([{"a": 1, "secret": "not output"}], ["a"])
        self.assertNotIn("secret", repr(result))
        self.assertNotIn("not output", repr(result))


if __name__ == "__main__":
    unittest.main()
