import unittest
from ai_engine import find_matches


class TestFindMatches(unittest.TestCase):
    def test_best_text_match_ranks_first(self):
        lost = {
            "name": "Black wallet",
            "category": "Wallet",
            "description": "black leather wallet lost near the university library",
            "location": "university library",
        }
        found = [
            {"id": 1, "name": "Blue backpack", "category": "Bag", "description": "blue bag with books", "location": "classroom"},
            {"id": 2, "name": "Black leather wallet", "category": "Wallet", "description": "black leather wallet found by library", "location": "university library"},
        ]
        results = find_matches(lost, found)
        self.assertEqual(results[0]["id"], 2)
        self.assertGreater(results[0]["similarity"], results[1]["similarity"])

    def test_empty_found_list(self):
        self.assertEqual(find_matches({"description": "wallet"}, []), [])

    def test_empty_lost_text(self):
        self.assertEqual(find_matches({"description": ""}, [{"description": "wallet"}]), [])


if __name__ == "__main__":
    unittest.main()
