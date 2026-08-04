"""Metadata inference tests."""

import unittest

from ace.intelligence.metadata import MetadataEngine

class TestMetadataEngine(unittest.TestCase):
    def test_production_environment(self):
        name = "stripe-prod-key"
        meta = MetadataEngine.analyze(name)
        self.assertEqual(meta.environment, "Production")
        self.assertEqual(meta.business_domain, "Payments")

    def test_development_environment(self):
        name = "dev-github-token"
        meta = MetadataEngine.analyze(name)
        self.assertEqual(meta.environment, "Development")
        self.assertEqual(meta.business_domain, "Development")

    def test_compliance_extraction(self):
        name = "pci-key"
        labels = {"compliance": "pci,hipaa"}
        meta = MetadataEngine.analyze(name, labels)
        self.assertIn("PCI-DSS", meta.compliance_tags)
        self.assertIn("HIPAA", meta.compliance_tags)

if __name__ == "__main__":
    unittest.main()
