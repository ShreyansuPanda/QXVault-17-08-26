"""Benchmark runner for CryptoEngine performance.

This module provides a lightweight, pure‑Python benchmark that repeatedly
executes the production ``CryptoEngine`` for the two predefined execution
profiles (standard AES and hybrid AES + ML‑KEM) and aggregates timing and
payload size statistics.

No production code is altered – the runner simply constructs fresh
``ExecutionContext`` objects, invokes ``engine.execute`` and reads the
metadata that the engine already records (encryption timings, optional
ML‑KEM encapsulation timings, etc.).
"""

from __future__ import annotations

import statistics
import time
from datetime import datetime
from typing import Dict, List

from ace.crypto.engine import CryptoEngine
from ace.decision.catalog import CRYPTO_PROFILES
from ace.models import (
    Secret,
    SecretType,
    Request,
    Operation,
    ExecutionContext,
)


class BenchmarkRunner:
    """Run a simple performance benchmark for the cryptographic engine.

    The benchmark measures encryption time (and optional ML‑KEM encapsulation
    time for the hybrid profile) over a configurable number of iterations.
    It also records payload size statistics.
    """

    def __init__(self) -> None:
        self._engine = CryptoEngine()

    def _build_context(self, secret_value: str, profile_name: str) -> ExecutionContext:
        """Create a fresh ExecutionContext for the given secret and profile.

        The construction mirrors the helper used in the test suite, ensuring
        that the same code paths are exercised.
        """
        secret = Secret(
            identifier="bench-id",
            name="benchmark",
            value=secret_value,
            secret_type=SecretType.API_KEY,
            description=None,
            metadata_reference=None,
            labels={},
            creation_time=datetime.utcnow(),
            expiration_time=None,
            owner="bench",
        )
        request = Request(
            request_id="bench-req",
            operation=Operation.ENCRYPT,
            timestamp=datetime.utcnow(),
            user_id="u",
            project_id="p",
            correlation_id="c",
        )
        profile = CRYPTO_PROFILES[profile_name]
        ctx = ExecutionContext(
            request=request,
            secret=secret,
            metadata=None,
            context_id="ctx-bench",
            pipeline_stage=None,
            processing_state=None,
            start_time=datetime.utcnow(),
            crypto_execution_profile=profile,
        )
        return ctx

    def _gather_stats(self, times: List[float]) -> Dict[str, float]:
        """Compute common statistical metrics for a list of timing values.

        Returns a dictionary with mean, median, min, max and standard
        deviation (0.0 when fewer than two samples).
        """
        if not times:
            return {
                "avg_encryption_ms": 0.0,
                "median_encryption_ms": 0.0,
                "min_encryption_ms": 0.0,
                "max_encryption_ms": 0.0,
                "std_encryption_ms": 0.0,
            }
        avg = statistics.mean(times)
        median = statistics.median(times)
        mn = min(times)
        mx = max(times)
        std = statistics.stdev(times) if len(times) > 1 else 0.0
        return {
            "avg_encryption_ms": avg,
            "median_encryption_ms": median,
            "min_encryption_ms": mn,
            "max_encryption_ms": mx,
            "std_encryption_ms": std,
        }

    def run(self, iterations: int = 100) -> Dict[str, Dict]:
        """Execute the benchmark.

        Parameters
        ----------
        iterations: int, optional
            Number of encryptions per profile (default 100).

        Returns
        -------
        dict
            Mapping of profile names to their collected statistics.
        """
        results: Dict[str, Dict] = {}
        profiles = ["STANDARD_AES", "HYBRID_AES_MLKEM"]
        for prof in profiles:
            # Warm‑up (do not record measurements)
            for _ in range(5):
                warm_ctx = self._build_context("warmup", prof)
                self._engine.execute(warm_ctx)

            enc_times: List[float] = []
            mlkem_times: List[float] = []
            ciphertext_bytes: List[int] = []
            nonce_bytes: List[int] = []
            encapsulated_bytes: List[int] = []

            # Measure total benchmark duration
            bench_start = time.perf_counter()
            for i in range(iterations):
                ctx = self._build_context(f"secret-{i}", prof)
                start = time.perf_counter()
                out_ctx = self._engine.execute(ctx)
                end = time.perf_counter()
                elapsed_ms = (end - start) * 1000
                enc_times.append(elapsed_ms)
                # Optional ML‑KEM timing from metadata (if present)
                meta = out_ctx.metadata or {}
                mlkem_time = meta.get("mlkem_encapsulation_ms")
                if mlkem_time is not None:
                    mlkem_times.append(mlkem_time)
                # Payload size details
                payload = out_ctx.encrypted_payload
                ciphertext_bytes.append(len(payload.ciphertext))
                nonce_bytes.append(len(payload.nonce))
                if getattr(payload, "encapsulated_key", None):
                    encapsulated_bytes.append(len(payload.encapsulated_key))  # type: ignore[arg-type]
                else:
                    encapsulated_bytes.append(0)
            bench_end = time.perf_counter()
            benchmark_duration_ms = (bench_end - bench_start) * 1000
            throughput_ops_per_sec = iterations / ((bench_end - bench_start))

            # Compute encryption timing statistics
            stats = self._gather_stats(enc_times)
            stats["iterations"] = iterations
            stats["benchmark_duration_ms"] = benchmark_duration_ms
            stats["throughput_ops_per_sec"] = throughput_ops_per_sec
            # Payload statistics (average values)
            stats["ciphertext_bytes"] = statistics.mean(ciphertext_bytes) if ciphertext_bytes else 0
            stats["nonce_bytes"] = statistics.mean(nonce_bytes) if nonce_bytes else 0
            stats["encapsulated_key_bytes"] = statistics.mean(encapsulated_bytes) if encapsulated_bytes else 0
            stats["total_payload_bytes"] = (
                stats["ciphertext_bytes"] + stats["nonce_bytes"] + stats["encapsulated_key_bytes"]
            )
            # Preserve ML‑KEM stats when available
            if mlkem_times:
                stats["avg_mlkem_ms"] = statistics.mean(mlkem_times)
                stats["median_mlkem_ms"] = statistics.median(mlkem_times)
                stats["min_mlkem_ms"] = min(mlkem_times)
                stats["max_mlkem_ms"] = max(mlkem_times)
                stats["std_mlkem_ms"] = statistics.stdev(mlkem_times) if len(mlkem_times) > 1 else 0.0
            results[prof] = stats
        return results
