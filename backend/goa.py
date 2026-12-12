import numpy as np
from .benchmark_functions import benchmark_value


def social_interaction(r, f=0.5, l=1.5):
    if r <= 1e-12:
        return np.zeros(1)
    return f * np.exp(-r / l) - np.exp(-r)


def run_goa(name, dimensions, population_size, iterations, seed, lb, ub, c_max=1.0,
            c_min=0.00001, f=0.5, l=1.5, initial_positions=None, max_evaluations=None):
    rng = np.random.default_rng(seed)
    if initial_positions is None:
        positions = rng.uniform(lb, ub, (population_size, dimensions))
    else:
        positions = np.asarray(initial_positions, dtype=float).copy()
    fitness = np.array([benchmark_value(name, x) for x in positions])
    eval_count = population_size
    best_idx = int(np.argmin(fitness))
    target = positions[best_idx].copy()
    best_fitness = float(fitness[best_idx])
    history = []
    trajectory = np.zeros((iterations, population_size, dimensions))

    for iteration in range(iterations):
        if max_evaluations is not None and eval_count >= max_evaluations:
            break
        c = c_max - iteration * (c_max - c_min) / max(1, iterations)
        new_positions = np.empty_like(positions)
        span = ub - lb
        for i in range(population_size):
            s_sum = np.zeros(dimensions)
            for j in range(population_size):
                if i == j:
                    continue
                delta = positions[j] - positions[i]
                distance = float(np.linalg.norm(delta))
                if distance <= 1e-12:
                    continue
                direction = delta / distance
                normalized = np.clip(distance / span, 1e-12, 1.0)
                strength = social_interaction(normalized, f=f, l=l)
                s_sum += direction * strength
            central = c * (s_sum * 0.5) + c * (target - positions[i])
            new_positions[i] = positions[i] + central
        positions = np.clip(new_positions, lb, ub)
        for i in range(population_size):
            if max_evaluations is not None and eval_count >= max_evaluations:
                break
            fitness[i] = benchmark_value(name, positions[i])
            eval_count += 1
        trajectory[iteration] = positions
        current_idx = int(np.argmin(fitness))
        if fitness[current_idx] < best_fitness:
            best_fitness = float(fitness[current_idx])
            target = positions[current_idx].copy()
        history.append({
            "iteration": iteration + 1,
            "best": best_fitness,
            "mean": float(np.mean(fitness)),
            "diversity": float(np.mean(np.std(positions, axis=0))),
            "evaluations": eval_count
        })
    return {"positions": positions, "fitness": fitness, "best_position": target,
            "best_fitness": best_fitness, "history": history, "trajectory": trajectory,
            "evaluations": eval_count}
