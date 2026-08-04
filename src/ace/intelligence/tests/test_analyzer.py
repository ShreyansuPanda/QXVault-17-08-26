"""Integration test for the full analyzer pipeline."""

import unittest

from ace.intelligence.analyzer import Analyzer

class TestAnalyzer(unittest.TestCase):
    def setUp(self):
        self.analyzer = Analyzer()

    def test_full_flow_openai(self):
        secret = "sk-proj-abcdef1234567890"
        name = "openai-prod-key"
        report = self.analyzer.analyze(secret, name)
        # Fingerprint
        self.assertEqual(report.fingerprint.provider, "OpenAI")
        self.assertEqual(report.fingerprint.credential_type, "API Key")
        # Encoding – not a JWT, should be None
        self.assertIsNone(report.encoding.encoding)
        # Entropy – should be reasonably high for a key
        self.assertGreater(report.entropy.entropy, 3.5)
        # Metadata – production inferred from name
        self.assertEqual(report.metadata.environment, "Production")
        # Confidence overall should be >0.5
        self.assertGreater(report.confidence.overall, 0.5)
        # Explanation should contain at least one reason per stage
        self.assertTrue(len(report.explanation.reasons) >= 4)

    def test_unknown_secret(self):
        secret = "randomstring"
        name = "mystery"
        report = self.analyzer.analyze(secret, name)
        self.assertIsNone(report.fingerprint.provider)
        self.assertIsNone(report.encoding.encoding)
        self.assertEqual(report.metadata.environment, None)
        self.assertTrue(report.confidence.overall >= 0.0)

if __name__ == "__main__":
    unittest.main()
