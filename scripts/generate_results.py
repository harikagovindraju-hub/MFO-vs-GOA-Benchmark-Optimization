import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.benchmark_functions import BENCHMARKS
from backend.experiment_runner import run_experiment


output = Path(__file__).resolve().parent.parent / "results"
output.mkdir(exist_ok=True)
all_results = {}
all_raw = []

for key, benchmark in BENCHMARKS.items():
    config = {
        "benchmark": key,
        "algorithm": "Compare Both",
        "population_size": 30,
        "iterations": 100,
        "dimensions": 2,
        "runs": 30,
        "seed": 42,
        "tolerance": 1e-6,
        "lb": benchmark["bounds"][0],
        "ub": benchmark["bounds"][1],
    }
    results, raw = run_experiment(config)
    all_results[key] = results
    all_raw.extend({**row, "benchmark": key} for row in raw)

with (output / "experimental-results.json").open("w", encoding="utf-8") as handle:
    json.dump(all_results, handle, indent=2)

with (output / "raw-results.csv").open("w", newline="", encoding="utf-8") as handle:
    fields = ["benchmark", "algorithm", "run", "fitness", "runtime_seconds", "evaluations"]
    writer = csv.DictWriter(handle, fieldnames=fields)
    writer.writeheader()
    writer.writerows({field: row.get(field, "") for field in fields} for row in all_raw)
