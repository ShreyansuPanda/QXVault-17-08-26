from ace.intelligence.analyzer import Analyzer

secret = "ghp_abcdefghijklmnopqrstuvwxyz"

analyzer = Analyzer()

report = analyzer.analyze(secret)

print(report)
print("\nFingerprint")
print(report.fingerprint)

print("\nEncoding")
print(report.encoding)

print("\nEntropy")
print(report.entropy)

print("\nQuality")
print(report.quality)

print("\nValidation")
print(report.validation)

print("\nLeakage")
print(report.leakage)

print("\nConfidence")
print(report.confidence)

print("\nExplanation")
print(report.explanation)

print("\nRecommendations")
print(report.recommendations)

print("\nMetadata")
print(report.metadata)