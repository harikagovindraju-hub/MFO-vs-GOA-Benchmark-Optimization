import numpy as np
from .benchmark_functions import benchmark_value


def run_mfo(name, dimensions, population_size, iterations, seed, lb, ub, b=1.0,
            initial_positions=None, max_evaluations=None):
    rng = np.random.default_rng(seed)
    if initial_positions is None:
        positions = rng.uniform(lb, ub, (population_size, dimensions))
    else:
        positions = np.asarray(initial_positions, dtype=float).copy()
    fitness = np.array([benchmark_value(name, x) for x in positions])
    eval_count = population_size
    best_idx = int(np.argmin(fitness))
    best_position = positions[best_idx].copy()
    best_fitness = float(fitness[best_idx])
    history = []
    trajectory = np.zeros((iterations, population_size, dimensions))

    for iteration in range(iterations):
        if max_evaluations is not None and eval_count >= max_evaluations:
            break
        order = np.argsort(fitness)
        positions_sorted = positions[order]
        fitness_sorted = fitness[order]
        flame_no = max(1, round(population_size - iteration * (population_size - 1) / iterations))
        flames = positions_sorted[:flame_no].copy()
        for i in range(population_size):
            for j in range(dimensions):
                if i < flame_no:
                    assigned = flames[i]
                else:
                    assigned = flames[-1]
                distance = abs(assigned[j] - positions[i, j])
                t = rng.uniform(-1, 1)
                positions[i, j] = distance * np.exp(b * t) * np.cos(2 * np.pi * t) + assigned[j]
        positions = np.clip(positions, lb, ub)
        for i in range(population_size):
            if max_evaluations is not None and eval_count >= max_evaluations:
                break
            fitness[i] = benchmark_value(name, positions[i])
            eval_count += 1
        trajectory[iteration] = positions
        current_idx = int(np.argmin(fitness))
        if fitness[current_idx] < best_fitness:
            best_fitness = float(fitness[current_idx])
            best_position = positions[current_idx].copy()
        history.append({
            "iteration": iteration + 1,
            "best": best_fitness,
            "mean": float(np.mean(fitness)),
            "diversity": float(np.mean(np.std(positions, axis=0))),
            "evaluations": eval_count
        })
    return {"positions": positions, "fitness": fitness, "best_position": best_position,
            "best_fitness": best_fitness, "history": history, "trajectory": trajectory,
            "evaluations": eval_count}
