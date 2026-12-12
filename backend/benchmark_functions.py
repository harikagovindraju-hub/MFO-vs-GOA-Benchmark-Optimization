import numpy as np


BENCHMARKS = {
    "sphere": {"name": "Sphere", "bounds": [-100.0, 100.0], "optimum": 0.0, "category": "Unimodal",
               "equation": "f(x) = sum(x_i^2)", "difficulty": "Simple separable basin"},
    "rosenbrock": {"name": "Rosenbrock", "bounds": [-30.0, 30.0], "optimum": 0.0, "category": "Unimodal",
                   "equation": "f(x) = sum(100(x_{i+1}-x_i^2)^2 + (x_i-1)^2)", "difficulty": "Narrow curved valley"},
    "schwefel222": {"name": "Schwefel 2.22", "bounds": [-10.0, 10.0], "optimum": 0.0, "category": "Unimodal",
                    "equation": "f(x) = sum(|x_i|) + product(|x_i|)", "difficulty": "Non-smooth and coupled"},
    "rastrigin": {"name": "Rastrigin", "bounds": [-5.12, 5.12], "optimum": 0.0, "category": "Multimodal",
                  "equation": "f(x) = 10d + sum(x_i^2 - 10 cos(2*pi*x_i))", "difficulty": "Many regularly spaced local minima"},
    "ackley": {"name": "Ackley", "bounds": [-32.768, 32.768], "optimum": 0.0, "category": "Multimodal",
               "equation": "f(x) = -20 exp(-0.2 sqrt(sum(x_i^2)/d)) - exp(sum(cos(2*pi*x_i))/d) + 20 + e", "difficulty": "Flat outer region with central basin"},
    "griewank": {"name": "Griewank", "bounds": [-600.0, 600.0], "optimum": 0.0, "category": "Multimodal",
                 "equation": "f(x) = sum(x_i^2)/4000 - product(cos(x_i/sqrt(i))) + 1", "difficulty": "Numerous regularly distributed minima"},
    "schwefel226": {"name": "Schwefel 2.26", "bounds": [-500.0, 500.0], "optimum": 0.0, "category": "Multimodal",
                    "equation": "f(x) = 418.9829*d - sum(x_i*sin(sqrt(abs(x_i))))", "difficulty": "Deceptive distant minima"},
    "zakharov": {"name": "Zakharov", "bounds": [-5.0, 10.0], "optimum": 0.0, "category": "Unimodal",
                 "equation": "f(x) = sum(x_i^2) + (sum(0.5*i*x_i))^2 + (sum(0.5*i*x_i))^4", "difficulty": "Plateau-like convergence"}
}


def shift_aware_schwefel(x: np.ndarray) -> float:
    d = len(x)
    return 418.9829 * d - float(np.sum(x * np.sin(np.sqrt(np.abs(x)))))


def benchmark_value(name: str, x: np.ndarray) -> float:
    x = np.asarray(x, dtype=float)
    d = len(x)
    if name == "sphere":
        return float(np.dot(x, x))
    if name == "rosenbrock":
        return float(np.sum(100.0 * (x[1:] - x[:-1] ** 2) ** 2 + (x[:-1] - 1) ** 2))
    if name == "schwefel222":
        return float(np.sum(np.abs(x)) + np.prod(np.abs(x)))
    if name == "rastrigin":
        return float(10 * d + np.sum(x ** 2 - 10 * np.cos(2 * np.pi * x)))
    if name == "ackley":
        first = -20 * np.exp(-0.2 * np.sqrt(np.sum(x ** 2) / d))
        second = -np.exp(np.sum(np.cos(2 * np.pi * x)) / d)
        return float(first + second + 20 + np.e)
    if name == "griewank":
        indices = np.arange(1, d + 1)
        return float(np.sum(x ** 2) / 4000 - np.prod(np.cos(x / np.sqrt(indices))) + 1)
    if name == "schwefel226":
        return shift_aware_schwefel(x)
    if name == "zakharov":
        indices = np.arange(1, d + 1)
        term = np.sum(0.5 * indices * x)
        return float(np.sum(x ** 2) + term ** 2 + term ** 4)
    raise ValueError(f"Unknown benchmark: {name}")
