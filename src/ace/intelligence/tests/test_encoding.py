"""Encoding detection tests."""

import unittest

from ace.intelligence.encoding import EncodingEngine

class TestEncodingEngine(unittest.TestCase):
    def test_jwt_detection(self):
        secret = "eyJhbGciOiJIUzI1NiJ9.eyJ1c2VyIjoiam9obiJ9.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"
        enc = EncodingEngine.detect(secret)
        self.assertEqual(enc.encoding, "JWT")
        self.assertGreater(enc.confidence, 0.9)

    def test_uuid_detection(self):
        secret = "123e4567-e89b-12d3-a456-426614174000"
        enc = EncodingEngine.detect(secret)
        self.assertEqual(enc.encoding, "UUID")

    def test_hex_detection(self):
        secret = "deadbeefdeadbeefdeadbeefdeadbeef"
        enc = EncodingEngine.detect(secret)
        self.assertEqual(enc.encoding, "Hex")

    def test_base64_detection(self):
        secret = "aGVsbG8gd29ybGQ="  # "hello world"
        enc = EncodingEngine.detect(secret)
        self.assertEqual(enc.encoding, "Base64")

if __name__ == "__main__":
    unittest.main()
