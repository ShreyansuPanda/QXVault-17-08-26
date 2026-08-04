import inspect
import oqs

print("=" * 60)
print("Constructor")
print("=" * 60)

try:
    print(inspect.signature(oqs.KeyEncapsulation))
except Exception as e:
    print("Could not inspect signature:", e)

print("\n")

print("=" * 60)
print("Help")
print("=" * 60)

help(oqs.KeyEncapsulation)

print("\n")

print("=" * 60)
print("Public methods")
print("=" * 60)

kem = oqs.KeyEncapsulation("ML-KEM-768")

for name in dir(kem):
    if not name.startswith("_"):
        attr = getattr(kem, name)
        if callable(attr):
            try:
                print(f"{name}{inspect.signature(attr)}")
            except Exception:
                print(name)