# QX Vault — Adaptive Cryptography Engine

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Proof%20of%20Concept-orange.svg)](#-current-status)

> **QX Vault** is an adaptive secrets management platform powered by the **Adaptive Cryptography Engine (ACE)**. Unlike traditional secret managers that apply uniform encryption, ACE dynamically analyzes each secret and automatically selects the optimal cryptographic profile based on classification, risk, policy, and execution context.

---

## Table of Contents

- [Architecture](#-architecture)
- [Features Implemented](#-features-implemented)
- [Security Features](#-security-features)
- [Current Status](#-current-status)
- [Roadmap](#-roadmap)
- [Planned Improvements](#-planned-improvements)
- [Technologies](#-technologies-used)
- [Repository Structure](#-repository-structure)
- [Installation](#-installation)
- [Running the Project](#-running-the-project)
- [Screenshots](#-screenshots)
- [Known Limitations](#-known-limitations)
- [Contributing](#-contributing)
- [License](#-license)

---

## Architecture

```text
                    +--------------------+
                    |   User Secret      |
                    +---------+----------+
                              |
                              ▼
                    Context Builder
                              |
                              ▼
                 Secret Classification
                              |
                              ▼
                     Risk Analysis
                              |
                              ▼
                     Policy Engine
                              |
                              ▼
                  Crypto Profile Selector
                              |
               +--------------+--------------+
               |                             |
               ▼                             ▼
      STANDARD_AES                 HYBRID_AES_MLKEM
               |                             |
               +--------------+--------------+
                              |
                              ▼
                    Encryption Engine
                              |
                              ▼
                       Storage Layer
```

---

## Features Implemented

### Adaptive Cryptography Engine

- ✅ Adaptive encryption pipeline with context-aware decisions
- ✅ Policy-driven encryption profiles
- ✅ Dynamic crypto profile selection based on risk and classification
- ✅ Extensible pipeline architecture (ingestion → classification → risk → policy → crypto → storage)

### Secret Classification

Automatically classifies secrets into categories:

- API Keys
- Tokens (OAuth, JWT, Bearer)
- Passwords (Database, Service Accounts)
- Certificates (SSL/TLS, Client Certs)
- Private Keys (SSH, PGP, PKCS#12)
- Generic Secrets

### Risk Analysis

- ✅ Multi-factor risk scoring
- ✅ Risk levels: Critical, High, Medium, Low
- ✅ Business context evaluation
- ✅ Environment awareness (dev/staging/prod)
- ✅ Confidence scoring

### Policy Engine

- ✅ Declarative security policies
- ✅ Security requirement mapping (encryption, PQ-readiness, hybrid, rotation)
- ✅ Compliance requirement tracking
- ✅ Crypto profile recommendation based on policy

### Adaptive Crypto Selection

| Profile | Algorithm | Key Management | Use Case |
|---------|-----------|----------------|----------|
| **STANDARD_AES** | AES-256-GCM | AES | General-purpose secrets |
| **HIGH_SECURITY_AES** | AES-256-GCM | AES + Rotation | Sensitive production secrets |
| **HYBRID_AES_MLKEM** | AES-256-GCM + ML-KEM-768 | Hybrid (KEM+DEM) | Post-quantum ready |
| **PQC_READY** | AES-256-GCM + ML-KEM-768 | PQC Migration | Future-proofing |

### Encryption Engine

- ✅ **AES-256-GCM** — Authenticated encryption with 12-byte nonces
- ✅ **ML-KEM-768 Hybrid** — NIST-standardized post-quantum KEM (Category 5)
- ✅ Secure nonce generation via `os.urandom(12)`
- ✅ Payload validation (key size, nonce size, algorithm)
- ✅ Authentication tag verification on decryption
- ✅ Immutable payload models (Pydantic `frozen=True`)
- ✅ Legacy payload backward compatibility

### Dashboard (Streamlit)

- ✅ Secret creation with classification & labels
- ✅ Secret listing with risk/crypto badges
- ✅ Secret details page with full metadata
- ✅ **Reveal / Hide workflow** with 30-second auto-hide timer
- ✅ Copy-to-clipboard for revealed secrets
- ✅ Executive summary card (classification, risk, policy, crypto, rotation, timestamps)
- ✅ Risk visualization (badges, scores)
- ✅ Crypto profile visualization (algorithm, hybrid status, rotation)

### Metadata Model

- ✅ Normalized `Metadata` model — single source of truth
- ✅ Automatic fallback from direct fields → `additional` dict
- ✅ Falsey-value preservation (0, False, empty string)
- ✅ Safe dataclass defaults (`field(default_factory=dict)`)
- ✅ Dashboard components consume normalized model directly

### Testing

- ✅ Standard AES encryption/decryption cycles
- ✅ Hybrid ML-KEM encryption/decryption cycles
- ✅ Invalid key ID rejection
- ✅ Missing encapsulated key detection
- ✅ Legacy payload compatibility
- ✅ Multiple encryption uniqueness (ciphertext, nonce, encapsulated key)
- ✅ Payload field validation
- ✅ Context builder, validator, normalizer tests
- ✅ Policy engine rule matching
- ✅ Risk engine scoring
- ✅ End-to-end pipeline verification

---

## Security Features

| Capability | Implementation |
|------------|----------------|
| **Symmetric Encryption** | AES-256-GCM (authenticated) |
| **Post-Quantum KEM** | ML-KEM-768 (Kyber-1024) via liboqs |
| **Hybrid Construction** | KEM+DEM: ML-KEM encapsulates AES session key |
| **Nonce Generation** | `os.urandom(12)` — 96-bit cryptographically secure |
| **Payload Validation** | Key size (32B), nonce size (12B), algorithm enum |
| **Authentication** | GCM tag verified on every decryption |
| **Error Handling** | Generic errors — no plaintext/key leakage |
| **Immutable Models** | Pydantic `frozen=True` for all crypto payloads |
| **Policy-Driven** | Encryption profile derived from security policy |
| **Adaptive Profiles** | Risk/classification/policy → crypto profile |

---

## Current Status

> **🚧 Advanced Proof of Concept**

The adaptive cryptography pipeline is **fully functional**. Core encryption workflows (classification → risk → policy → profile selection → encryption → storage → reveal) are implemented and tested.

The remaining work focuses on **production infrastructure**, **enterprise security**, and **operational capabilities** (see [Roadmap](#-roadmap) and [Known Limitations](#-known-limitations)).

---

## Roadmap

| Status | Feature |
|--------|---------|
| ✅ | Adaptive Crypto Engine |
| ✅ | Secret Classification |
| ✅ | Risk Analysis |
| ✅ | Policy Engine |
| ✅ | Crypto Profile Selection |
| ✅ | AES-256-GCM Encryption |
| ✅ | Hybrid ML-KEM Encryption |
| ✅ | Dashboard (Streamlit) |
| ✅ | Secret Reveal / Hide / Copy |
| 🚧 | Persistent Key Management |
| 🚧 | Supabase/PostgreSQL Storage |
| 🚧 | Authentication & User Management |
| 🚧 | Key Rotation & Re-encryption |
| 🚧 | Audit Logging |
| 🚧 | Role-Based Access Control (RBAC) |
| 🚧 | Multi-user Support |
| 🚧 | HSM / KMS Integration |
| 🚧 | Production Hardening |
| 📅 | Multi-Tenant Vaults |
| 📅 | Secret Versioning |
| 📅 | API Gateway / REST API |
| 📅 | Enterprise Compliance Reporting |

---

## Planned Improvements

### Security

- 🔐 Persistent encrypted key storage (wrapped by master key)
- 🔐 HKDF-SHA256 key derivation from ML-KEM shared secrets
- 🔐 Associated Authenticated Data (AAD) binding for AES-GCM
- 🔐 Key rotation with automated re-encryption workflows
- 🔐 Key versioning & payload versioning
- 🔐 HSM / KMS integration (AWS KMS, Azure Key Vault, HashiCorp Vault)
- 🔐 Per-tenant ML-KEM key pairs with rotation
- 🔐 Domain separation for cryptographic keys

### Infrastructure

- ☁️ Supabase / PostgreSQL backend
- 🔐 Authentication (OAuth, OIDC, API keys)
- 👥 User management & RBAC
- 📋 Audit logging (immutable, tamper-evident)
- 📊 Metrics & telemetry (OpenTelemetry)
- 🐳 Containerized deployment (Docker, Helm)

### User Experience

- 📈 Dashboard analytics (risk trends, crypto profile distribution)
- 🔄 Secret lifecycle visualization
- 📊 Risk & compliance dashboards
- 📧 Notification system (rotation due, policy violations)
- 🎨 Improved UI/UX (dark mode, responsive design)

### Enterprise Features

- 🏢 Multi-tenant vault isolation
- 📜 Secret version history & rollback
- 🌐 API Gateway with rate limiting
- 💻 CLI & SDK (Python, Go, TypeScript)
- 📋 Compliance reporting (SOC2, PCI-DSS, GDPR)
- 🔄 Disaster recovery & backup

---

## Technologies Used

| Category | Technology |
|----------|------------|
| **Language** | Python 3.10+ |
| **Frontend** | Streamlit |
| **Validation** | Pydantic v2 |
| **Cryptography** | `cryptography` (AES-GCM), `liboqs` (ML-KEM-768) |
| **Current Storage** | SQLite |
| **Planned Storage** | Supabase, PostgreSQL |
| **Testing** | pytest, pytest-asyncio |
| **Architecture** | Pipeline stages, Strategy pattern, Immutable models |

---

## Repository Structure

```text
QX-VAULT-V3/
├── ace/                          # Adaptive Cryptography Engine
│   ├── crypto/                   # Encryption subsystem
│   │   ├── encryptor.py          # AES-256-GCM encryption
│   │   ├── decryptor.py          # AES-256-GCM decryption
│   │   ├── key_manager.py        # Symmetric key management
│   │   ├── pq_key_manager.py     # ML-KEM key pair management
│   │   ├── mlkem_provider.py     # liboqs ML-KEM wrapper
│   │   ├── nonce_manager.py      # Secure nonce generation
│   │   ├── validator.py          # Crypto parameter validation
│   │   ├── models.py             # EncryptedPayload, KeyInfo, etc.
│   │   ├── engine.py             # CryptoEngine orchestrator
│   │   └── constants.py          # CryptoAlgorithm enum
│   ├── decision/                 # Profile selection
│   │   ├── catalog/              # Crypto profile definitions
│   │   ├── selector/             # AdaptiveProfileSelector
│   │   ├── matrix/               # Decision matrix
│   │   └── rules/                # Selection rules
│   ├── selector.py               # AdaptiveCryptoSelector facade
│   ├── adaptive_decision_engine.py
│   ├── stages/                   # Pipeline stages
│   │   ├── crypto_engine.py
│   │   ├── crypto_selector_stage.py
│   │   ├── context_builder.py
│   │   ├── secret_classifier.py
│   │   ├── risk_analyzer.py
│   │   └── policy_engine.py
│   ├── classification/           # Secret classification
│   ├── risk/                     # Risk scoring & profiling
│   ├── policy/                   # Policy engine & models
│   ├── rotation/                 # Key rotation utilities
│   ├── storage/                  # Storage abstraction
│   │   ├── models.py             # StoredSecret, StorageMetadata
│   │   ├── sqlite_provider.py
│   │   ├── repository.py
│   │   └── service.py
│   ├── models/                   # Core domain models
│   │   ├── execution_context.py
│   │   ├── secret.py
│   │   ├── request.py
│   │   ├── crypto_execution_profile.py
│   │   └── security_policy.py
│   ├── engine.py                 # AdaptiveCryptographyEngine
│   ├── gateway.py                # Pipeline orchestrator
│   └── pipeline.py               # Pipeline execution
├── dashboard/                    # Streamlit UI
│   ├── pages/                    # Pages (dashboard, secret_details, etc.)
│   ├── components/               # Reusable UI components
│   ├── services/                 # API client
│   ├── models/                   # Dashboard-specific models
│   └── utils/                    # Formatters, validators
├── api/                          # FastAPI REST API
│   ├── controllers.py
│   ├── routes.py
│   ├── schemas.py
│   ├── service.py
│   └── app.py
├── tests/                        # Test suite
│   ├── test_api.py
│   ├── test_hybrid_crypto.py
│   ├── test_engine.py
│   ├── test_end_to_end_pipeline.py
│   └── ... (64 tests total)
└── benchmark/                    # Performance benchmarking
```

---

## Installation

```bash
# Clone the repository
git clone https://github.com/your-org/qx-vault.git
cd qx-vault

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install liboqs (required for ML-KEM)
# See: https://github.com/open-quantum-safe/liboqs-python
pip install oqs
```

**Requirements:**
- Python 3.10+
- liboqs (for ML-KEM-768)
- SQLite (included in Python stdlib)

---

## Running the Project

### Start the API Server

```bash
# From project root
uvicorn api.app:app --reload --port 8000
```

### Start the Dashboard

```bash
# In a separate terminal
streamlit run dashboard/main.py
```

### Run Tests

```bash
# All tests
pytest tests/ -v

# Specific suites
pytest tests/test_hybrid_crypto.py -v
pytest tests/test_end_to_end_pipeline.py -v
pytest tests/test_api.py -k reveal -v
```

---

## Screenshots

> *Screenshots to be added*

### Dashboard Overview
![Dashboard](docs/screenshots/dashboard.png)

### Secret Creation
![Secret Creation](docs/screenshots/secret_creation.png)

### Secret Details with Adaptive Crypto
![Secret Details](docs/screenshots/secret_details.png)

### Risk Analysis Visualization
![Risk Analysis](docs/screenshots/risk_analysis.png)

### Adaptive Crypto Selection
![Crypto Selection](docs/screenshots/crypto_selection.png)

---

## Known Limitations

> **Transparent disclosure:** This is a **Proof of Concept**. The following limitations exist in the current implementation:

| Limitation | Impact | Planned Resolution |
|------------|--------|-------------------|
| **In-memory key management** | Keys lost on restart; cannot decrypt after process exit | Persistent encrypted key storage + HSM/KMS |
| **No authentication** | Anyone with dashboard access can manage secrets | OAuth/OIDC + RBAC |
| **No persistent key storage** | No key hierarchy, no master key wrapping | Supabase/PostgreSQL + key hierarchy |
| **No audit logging** | No compliance trail | Immutable audit log with tamper evidence |
| **No RBAC** | All users have full access | Role-based access control |
| **Single static ML-KEM key pair** | Compromise = total vault compromise | Per-tenant key pairs with rotation |
| **No KDF for ML-KEM shared secret** | Direct use violates KEM+DEM best practice | HKDF-SHA256 with context binding |
| **No AAD in AES-GCM** | Ciphertext not bound to context | AAD with secret_id, user_id, timestamp |
| **No production deployment** | Not hardened for production | Containerization, monitoring, HA |

---

## Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

### Development Workflow

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes with tests
4. Run the test suite (`pytest tests/ -v`)
5. Submit a Pull Request

### Code Standards

- Type hints required for all public APIs
- Pydantic models for all data structures
- Comprehensive docstrings (Google style)
- Immutable-by-default (`frozen=True`)
- Tests for all new functionality

---

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## Acknowledgments

- **Open Quantum Safe** — liboqs / ML-KEM implementation
- **cryptography.io** — AES-GCM and primitives
- **Pydantic** — Data validation and serialization
- **Streamlit** — Rapid dashboard development
- **FastAPI** — Modern API framework

---

*Built with cryptographic rigor. Designed for the post-quantum era.*