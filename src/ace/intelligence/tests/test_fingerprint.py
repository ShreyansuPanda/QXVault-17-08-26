"""Unit tests for the fingerprint detection engine.
Only a small subset – the full suite would contain 100+ patterns.
"""

import unittest

from ace.intelligence.fingerprint import FingerprintEngine

class TestFingerprintEngine(unittest.TestCase):
    def test_openai_key(self):
        secret = "sk-proj-1234567890abcdef"
        fp = FingerprintEngine.detect(secret)
        self.assertEqual(fp.provider, "OpenAI")
        self.assertEqual(fp.credential_type, "API Key")
        self.assertGreater(fp.confidence, 0.9)

    def test_stripe_key(self):
        secret = "sk_test_1234567890"
        fp = FingerprintEngine.detect(secret)
        self.assertEqual(fp.provider, "Stripe")
        self.assertEqual(fp.credential_type, "API Key")

    def test_jwt(self):
        secret = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0IiwiaXNzIjoiYXV0aC5leGFtcGxlLmNvbSJ9.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"
        fp = FingerprintEngine.detect(secret)
        self.assertEqual(fp.provider, "Generic")
        self.assertEqual(fp.credential_type, "JWT")

    def test_unknown(self):
        secret = "randomstringthatdoesnotmatch"
        fp = FingerprintEngine.detect(secret)
        self.assertIsNone(fp.provider)
        self.assertEqual(fp.confidence, 0.0)

if __name__ == "__main__":
    unittest.main()
