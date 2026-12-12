import numpy as np
from backend.benchmark_functions import benchmark_value, BENCHMARKS
from backend.mfo import run_mfo
from backend.goa import run_goa


def test_benchmark_optima():
    assert abs(benchmark_value("sphere", np.zeros(5))) < 1e-12
    assert abs(benchmark_value("rastrigin", np.zeros(5))) < 1e-12
    assert abs(benchmark_value("ackley", np.zeros(5))) < 1e-12
    assert abs(benchmark_value("griewank", np.zeros(5))) < 1e-12
    assert abs(benchmark_value("schwefel222", np.zeros(5))) < 1e-12
    assert abs(benchmark_value("zakharov", np.zeros(5))) < 1e-12
    assert abs(benchmark_value("rosenbrock", np.ones(5))) < 1e-12


def test_fixed_seed_reproducibility_and_boundaries():
    lb, ub = -100.0, 100.0
    mfo_a = run_mfo("sphere", 5, 10, 20, 123, lb, ub)
    mfo_b = run_mfo("sphere", 5, 10, 20, 123, lb, ub)
    goa_a = run_goa("sphere", 5, 10, 20, 123, lb, ub)
    goa_b = run_goa("sphere", 5, 10, 20, 123, lb, ub)
    assert mfo_a["best_fitness"] == mfo_b["best_fitness"]
    assert goa_a["best_fitness"] == goa_b["best_fitness"]
    assert np.isfinite(mfo_a["best_fitness"]) and np.isfinite(goa_a["best_fitness"])
    assert np.all(mfo_a["positions"] >= lb) and np.all(mfo_a["positions"] <= ub)
    assert np.all(goa_a["positions"] >= lb) and np.all(goa_a["positions"] <= ub)


def test_best_so_far_never_increases():
    result = run_mfo("rastrigin", 2, 12, 30, 7, -5.12, 5.12)
    values = [h["best"] for h in result["history"]]
    assert all(a >= b for a, b in zip(values, values[1:]))
