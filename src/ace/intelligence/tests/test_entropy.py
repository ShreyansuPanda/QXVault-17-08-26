"""Tests for the entropy analysis engine."""

import unittest

from ace.intelligence.entropy import EntropyEngine

class TestEntropyEngine(unittest.TestCase):
    def test_high_entropy(self):
        secret = "aB3$%kL9!xY2#Zm7Q"
        ent = EntropyEngine.analyze(secret)
        self.assertGreater(ent.entropy, 4.0)
        self.assertFalse(ent.weak)

    def test_low_entropy(self):
        secret = "password123"
        ent = EntropyEngine.analyze(secret)
        self.assertLess(ent.entropy, 3.5)
        self.assertTrue(ent.weak)

if __name__ == "__main__":
    unittest.main()
