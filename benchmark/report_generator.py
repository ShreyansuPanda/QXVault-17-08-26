"""Report generation for CryptoEngine benchmark.

This module runs the existing :class:`benchmark.benchmark_runner.BenchmarkRunner`,
serialises the raw results to JSON and CSV, and creates a set of comparative
charts using ``matplotlib``.

No production code is touched – the runner is used exactly as a normal user
would.  All files are written under a configurable ``output_dir`` which is
created automatically if missing.
"""

from __future__ import annotations

import csv
import json
import statistics
from datetime import datetime
from pathlib import Path
from typing import Dict, List

import matplotlib.pyplot as plt

from .benchmark_runner import BenchmarkRunner


class ReportGenerator:
    # ---------- Filename constants ----------
    OUTPUT_JSON = "benchmark_results.json"
    OUTPUT_CSV = "benchmark_results.csv"
    SUMMARY_TXT = "benchmark_summary.txt"
    LATENCY_CHART = "encryption_latency.png"
    THROUGHPUT_CHART = "throughput.png"
    PAYLOAD_CHART = "payload_size.png"
    MLKEM_CHART = "mlkem_time.png"
    """Generate benchmark reports and visualisations.

    The public API is a single ``generate`` method which runs the benchmark,
    persists the raw data, produces a flattened CSV table and creates a few
    simple bar-charts suitable for inclusion in a project report.
    """

    def __init__(self) -> None:
        self._runner = BenchmarkRunner()

    def _bar_chart(self, values: List[float], labels: List[str], title: str, ylabel: str, filename: str) -> None:
        """Draw a simple bar chart and save it as ``filename``.

        The method is kept inside the class for readability; it mirrors the
        previous inner function.
        """
        plt.figure(figsize=(6, 4))
        bars = plt.bar(labels, values, color="steelblue")
        plt.title(title)
        plt.ylabel(ylabel)
        for bar in bars:
            height = bar.get_height()
            plt.annotate(f"{height:.3f}", xy=(bar.get_x() + bar.get_width() / 2, height),
                         xytext=(0, 3), textcoords="offset points", ha="center", va="bottom")
        plt.tight_layout()
        plt.savefig(Path(self._output_dir) / filename)
        plt.close()

    def generate(self, iterations: int = 100, output_dir: str = "benchmark/output") -> Dict[str, Dict]:
        """Execute the benchmark and write outputs.

        Parameters
        ----------
        iterations: int, optional
            Number of encryptions per profile (default 100).
        output_dir: str, optional
            Directory where all generated files are stored.
        """
        # ------------------------------------------------------------------
        # 1️⃣ Run the benchmark
        # ------------------------------------------------------------------
        results: Dict[str, Dict] = self._runner.run(iterations=iterations)

        # ------------------------------------------------------------------
        # 2️⃣ Persist raw JSON
        # ------------------------------------------------------------------
        self._output_dir = output_dir
        out_path = Path(self._output_dir)
        out_path.mkdir(parents=True, exist_ok=True)
        json_path = out_path / self.OUTPUT_JSON
        wrapper = {
            "generated_at": datetime.utcnow().isoformat(),
            "iterations": iterations,
            "profiles": results,
        }
        json_path.write_text(json.dumps(wrapper, indent=2, default=str))

        # ------------------------------------------------------------------
        # 3️⃣ Flatten to CSV – one row per profile
        # ------------------------------------------------------------------
        csv_path = out_path / "benchmark_results.csv"
        with csv_path.open("w", newline="") as csvfile:
            writer = csv.writer(csvfile)
            header = [
                "Profile",
                "Iterations",
                "Average Encryption (ms)",
                "Median Encryption (ms)",
                "Minimum Encryption (ms)",
                "Maximum Encryption (ms)",
                "Std Dev Encryption (ms)",
                "Benchmark Duration (ms)",
                "Throughput (ops/sec)",
                "Ciphertext Bytes",
                "Nonce Bytes",
                "Encapsulated Key Bytes",
                "Total Payload Bytes",
                "Average ML-KEM (ms)",
                "Median ML-KEM (ms)",
                "Maximum ML-KEM (ms)"
            ]
            writer.writerow(header)
            for profile, data in results.items():
                writer.writerow([
                    profile,
                    iterations,
                    data.get("avg_encryption_ms", 0),
                    data.get("median_encryption_ms", 0),
                    data.get("min_encryption_ms", 0),
                    data.get("max_encryption_ms", 0),
                    data.get("std_encryption_ms", 0),
                    data.get("benchmark_duration_ms", 0),
                    data.get("throughput_ops_per_sec", 0),
                    data.get("ciphertext_bytes", 0),
                    data.get("nonce_bytes", 0),
                    data.get("encapsulated_key_bytes", 0),
                    data.get("total_payload_bytes", 0),
                    data.get("avg_mlkem_ms", ""),
                    data.get("median_mlkem_ms", ""),
                    data.get("max_mlkem_ms", "")
                ])

        # ------------------------------------------------------------------
        # 4️⃣ Helper to draw a simple bar chart with value labels
        # ------------------------------------------------------------------
        # Human-friendly labels for charts
        label_map = {"STANDARD_AES": "AES-256-GCM", "HYBRID_AES_MLKEM": "AES + ML-KEM"}
        chart_labels = [label_map.get(p, p) for p in results.keys()]

        # Encryption latency chart (average encryption time)
        avg_enc = [results[p].get("avg_encryption_ms", 0) for p in results.keys()]
        self._bar_chart(avg_enc, chart_labels, "Average Encryption Latency", "ms", self.LATENCY_CHART)

        # ------------------------------------------------------------------
        # 6️⃣ Throughput chart (operations per second)
        # ------------------------------------------------------------------
        throughput = [results[p].get("throughput_ops_per_sec", 0) for p in results.keys()]
        self._bar_chart(throughput, chart_labels, "Throughput (operations/sec)", "ops/sec", self.THROUGHPUT_CHART)

        # ------------------------------------------------------------------
        # 7️⃣ Payload size chart (total payload bytes)
        # ------------------------------------------------------------------
        total_payload = [results[p].get("total_payload_bytes", 0) for p in results.keys()]
        self._bar_chart(total_payload, chart_labels, "Average Total Payload Size", "bytes", self.PAYLOAD_CHART)

        # ------------------------------------------------------------------
        # 8️⃣ ML-KEM encapsulation time chart (if any profile provides it)
        # ------------------------------------------------------------------
        mlkem_available = any("avg_mlkem_ms" in data for data in results.values())
        if mlkem_available:
            mlkem_vals = [results[p].get("avg_mlkem_ms", 0) for p in results.keys()]
            self._bar_chart(mlkem_vals, chart_labels, "Average ML-KEM Encapsulation Time", "ms", self.MLKEM_CHART)

        # ------------------------------------------------------------------
        # 9️⃣ Console summary for quick inspection
        # ------------------------------------------------------------------
        print("=" * 30)
        print("QxVault Benchmark Summary")
        print("=" * 30)
        print(f"\nIterations per profile: {iterations}\n")
        for profile, data in results.items():
            print(f"{profile}")
            print(f"  Average Encryption   : {data.get('avg_encryption_ms', 0):.3f} ms")
            print(f"  Median Encryption    : {data.get('median_encryption_ms', 0):.3f} ms")
            print(f"  Max Encryption       : {data.get('max_encryption_ms', 0):.3f} ms")
            print(f"  Throughput (ops/sec) : {data.get('throughput_ops_per_sec', 0):.2f}")
            print(f"  Total Payload Bytes  : {data.get('total_payload_bytes', 0)}")
            if "avg_mlkem_ms" in data:
                print(f"  Avg ML-KEM encapsulation : {data.get('avg_mlkem_ms', 0):.3f} ms")
            print()
        # --------------------------------------------------------------
        # 10️⃣ Performance Comparison (if both profiles present)
        # --------------------------------------------------------------
        # Ensure both profiles exist before comparison
        if "STANDARD_AES" in results and "HYBRID_AES_MLKEM" in results:
            aes = results["STANDARD_AES"]
            hybrid = results["HYBRID_AES_MLKEM"]
            comparison = {}
        else:
            aes = None
            hybrid = None
            comparison = {}
        if aes and hybrid:
            # Latency overhead %
            aes_lat = aes.get('avg_encryption_ms', 0)
            hyb_lat = hybrid.get('avg_encryption_ms', 0)
            if aes_lat > 0:
                latency_overhead = ((hyb_lat - aes_lat) / aes_lat) * 100
                comparison['latency_overhead_percent'] = round(latency_overhead, 2)
            # Payload overhead %
            aes_payload = aes.get('total_payload_bytes', 0)
            hyb_payload = hybrid.get('total_payload_bytes', 0)
            if aes_payload > 0:
                payload_overhead = ((hyb_payload - aes_payload) / aes_payload) * 100
                comparison['payload_overhead_percent'] = round(payload_overhead, 2)
            # Throughput difference %
            aes_tp = aes.get('throughput_ops_per_sec', 0)
            hyb_tp = hybrid.get('throughput_ops_per_sec', 0)
            if aes_tp > 0:
                throughput_diff = ((hyb_tp - aes_tp) / aes_tp) * 100
                comparison['throughput_difference_percent'] = round(throughput_diff, 2)
            # ML-KEM contribution % of total encryption (if available)
            mlkem = hybrid.get('avg_mlkem_ms')
            if mlkem is not None and hyb_lat > 0:
                mlkem_pct = (mlkem / hyb_lat) * 100
                comparison['mlkem_percentage_of_total'] = round(mlkem_pct, 2)
            # Print comparison block
            print("=" * 30)
            print("Performance Comparison")
            print("=" * 30)
            print(f"Latency Overhead      : {comparison.get('latency_overhead_percent', 0):.2f} %")
            print(f"Payload Overhead      : {comparison.get('payload_overhead_percent', 0):.2f} %")
            print(f"Throughput Difference : {comparison.get('throughput_difference_percent', 0):.2f} %")
            mlk = comparison.get('mlkem_percentage_of_total')
            if mlk is not None:
                print(f"ML-KEM Contribution   : {mlk:.2f} %")
            print()
        print(f"Reports written to {out_path.resolve()}")
        # Write benchmark summary text file
        summary_path = out_path / self.SUMMARY_TXT
        lines = []
        lines.append("QxVault Benchmark Summary")
        lines.append("=" * 30)
        lines.append(f"Iterations per profile: {iterations}\n")
        for profile, data in results.items():
            lines.append(f"{profile}")
            lines.append(f"  Average Encryption   : {data.get('avg_encryption_ms', 0):.3f} ms")
            lines.append(f"  Median Encryption    : {data.get('median_encryption_ms', 0):.3f} ms")
            lines.append(f"  Max Encryption       : {data.get('max_encryption_ms', 0):.3f} ms")
            lines.append(f"  Throughput (ops/sec) : {data.get('throughput_ops_per_sec', 0):.2f}")
            lines.append(f"  Total Payload Bytes  : {data.get('total_payload_bytes', 0)}")
            if "avg_mlkem_ms" in data:
                lines.append(f"  Avg ML-KEM encapsulation : {data.get('avg_mlkem_ms', 0):.3f} ms")
            lines.append("")
        # Append performance comparison to summary if available
        if comparison:
            lines.append("=" * 30)
            lines.append("Performance Comparison")
            lines.append("=" * 30)
            lines.append(f"Latency Overhead      : {comparison.get('latency_overhead_percent', 0):.2f} %")
            lines.append(f"Payload Overhead      : {comparison.get('payload_overhead_percent', 0):.2f} %")
            lines.append(f"Throughput Difference : {comparison.get('throughput_difference_percent', 0):.2f} %")
            mlk = comparison.get('mlkem_percentage_of_total')
            if mlk is not None:
                lines.append(f"ML-KEM Contribution   : {mlk:.2f} %")
            lines.append("=" * 30)
        lines.append(f"Reports written to {out_path.resolve()}")
        summary_path.write_text("\n".join(lines))
        # Add comparison data to JSON wrapper and rewrite JSON file
        if comparison:
            wrapper['comparison'] = comparison
            json_path.write_text(json.dumps(wrapper, indent=2, default=str))
        return results
