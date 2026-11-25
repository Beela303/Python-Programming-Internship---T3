import unittest
from pipeline.analytics import build_analytics


class AnalyticsTests(unittest.TestCase):
    def test_counts_and_average(self):
        data = {
            "posts": [{"id": 1, "userId": 7}, {"id": 2, "userId": 7}],
            "users": [{"id": 7, "name": "Ada"}],
            "comments": [{"id": 1, "postId": 1}, {"id": 2, "postId": 1}],
        }
        result = build_analytics(data)
        self.assertEqual(result["posts_per_user"], {7: 2})
        self.assertEqual(result["comments_per_post"], {1: 2})
        self.assertEqual(result["average_comments_per_post"], 1.0)


if __name__ == "__main__":
    unittest.main()
