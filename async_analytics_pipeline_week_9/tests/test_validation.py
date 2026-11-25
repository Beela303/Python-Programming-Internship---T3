import unittest
from pipeline.validation import validate_records


class ValidationTests(unittest.TestCase):
    def test_accepts_valid_and_rejects_missing_fields(self):
        data = {"posts": [
            {"id": 1, "userId": 2, "title": "Title", "body": "Body"},
            {"id": 2, "userId": 2, "title": "", "body": "Body"},
        ]}
        accepted, rejected = validate_records(data)
        self.assertEqual(len(accepted["posts"]), 1)
        self.assertEqual(len(rejected), 1)

    def test_rejects_duplicate_ids(self):
        item = {"id": 1, "userId": 2, "title": "T", "body": "B"}
        accepted, rejected = validate_records({"posts": [item, item]})
        self.assertEqual(len(accepted["posts"]), 1)
        self.assertIn("duplicate", rejected[0]["reason"])


if __name__ == "__main__":
    unittest.main()
