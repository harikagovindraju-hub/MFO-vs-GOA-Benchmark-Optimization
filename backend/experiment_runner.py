import time
import numpy as np
from .benchmark_functions import benchmark_value
from .mfo import run_mfo
from .goa import run_goa


def run_experiment(config):
    name = config["benchmark"]
    dims = int(config.get("dimensions", 2))
    pop = int(config.get("population_size", 30))
    iterations = int(config.get("iterations", 500))
    runs = int(config.get("runs", 30))
    seed = int(config.get("seed", 42))
    tolerance = float(config.get("tolerance", 1e-6))
    lb = float(config["lb"])
    ub = float(config["ub"])
    algorithm = config.get("algorithm", "MFO")
    max_evaluations = pop * (iterations + 1)

    algorithms = ["MFO", "GOA"] if algorithm == "Compare Both" else [algorithm]
    results = {}
    raw = []
    for alg in algorithms:
        fitnesses = []
        times = []
        evals = []
        reached = []
        histories = []
        best_positions = []
        for run in range(runs):
            rng = np.random.default_rng(seed + run)
            initial = rng.uniform(lb, ub, (pop, dims))
            start = time.perf_counter()
            if alg == "MFO":
                result = run_mfo(name, dims, pop, iterations, seed + run, lb, ub,
                                 initial_positions=initial, max_evaluations=max_evaluations)
            else:
                result = run_goa(name, dims, pop, iterations, seed + run, lb, ub,
                                 initial_positions=initial, max_evaluations=max_evaluations)
            elapsed = time.perf_counter() - start
            fitnesses.append(result["best_fitness"])
            times.append(elapsed)
            evals.append(result["evaluations"])
            reached.append(result["best_fitness"] <= tolerance)
            histories.append(result["history"])
            best_positions.append(result["best_position"].tolist())
            raw.append({"algorithm": alg, "run": run + 1, "fitness": result["best_fitness"],
                        "runtime_seconds": elapsed, "evaluations": result["evaluations"],
                        "history": result["history"]})

        fitnesses = np.asarray(fitnesses)
        mean_history = None
        if histories:
            length = min(len(h) for h in histories)
            values = np.asarray([[h[i]["best"] for i in range(length)] for h in histories])
            mean_history = values.mean(axis=0).tolist()
            std_history = values.std(axis=0, ddof=1).tolist() if runs > 1 else [0.0] * length
        else:
            std_history = []

        results[alg] = {
            "best_fitness": float(np.min(fitnesses)),
            "worst_fitness": float(np.max(fitnesses)),
            "mean_fitness": float(np.mean(fitnesses)),
            "median_fitness": float(np.median(fitnesses)),
            "std_fitness": float(np.std(fitnesses, ddof=1)) if runs > 1 else 0.0,
            "runtime_seconds": float(np.sum(times)),
            "evaluations": int(np.mean(evals)),
            "success_rate": float(np.mean(reached)),
            "mean_history": mean_history or [],
            "std_history": std_history,
            "best_positions": best_positions
        }
    return results, raw
