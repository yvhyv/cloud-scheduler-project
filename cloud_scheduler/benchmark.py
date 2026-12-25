import random
import time
from .subarray import maximum_subarray_divide_conquer, maximum_subarray_kadane

def run_benchmark(sizes=(1000, 5000, 10000, 50000, 100000, 500000), seed=42):
    rng = random.Random(seed)
    rows = []
    for n in sizes:
        values = [rng.randint(-20, 20) for _ in range(n)]
        t0 = time.perf_counter()
        result_dc = maximum_subarray_divide_conquer(values)
        dc_time = time.perf_counter() - t0
        t0 = time.perf_counter()
        result_kadane = maximum_subarray_kadane(values)
        kadane_time = time.perf_counter() - t0
        if result_dc[2] != result_kadane[2]:
            raise AssertionError("D&C and Kadane results disagree.")
        rows.append({"T": n, "divide_conquer_seconds": dc_time,
                     "kadane_seconds": kadane_time, "maximum_sum": result_dc[2]})
        print(f"T={n:>7} | D&C={dc_time:.6f}s | Kadane={kadane_time:.6f}s")
    return rows

def save_benchmark(rows, csv_path="benchmark_results.csv", plot_path="benchmark.png"):
    import csv
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    try:
        import matplotlib.pyplot as plt
        x = [r["T"] for r in rows]
        plt.figure()
        plt.plot(x, [r["divide_conquer_seconds"] for r in rows], marker="o", label="Divide & Conquer O(T log T)")
        plt.plot(x, [r["kadane_seconds"] for r in rows], marker="o", label="Kadane O(T)")
        plt.xlabel("Number of CPU deltas (T)")
        plt.ylabel("Runtime (seconds)")
        plt.title("Maximum Subarray Benchmark")
        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        plt.savefig(plot_path, dpi=150)
        plt.close()
        print(f"Graph saved to {plot_path}")
    except ImportError:
        print("matplotlib not installed: CSV saved; install it with pip install matplotlib.")
