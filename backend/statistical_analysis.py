import numpy as np
from scipy.stats import wilcoxon, friedmanchisquare


def summarize(values):
    values = np.asarray(values, dtype=float)
    if len(values) == 0:
        return {}
    mean = float(np.mean(values))
    std = float(np.std(values, ddof=1)) if len(values) > 1 else 0.0
    ci95 = 1.96 * std / np.sqrt(len(values)) if len(values) > 1 else 0.0
    return {
        "mean": mean,
        "median": float(np.median(values)),
        "minimum": float(np.min(values)),
        "maximum": float(np.max(values)),
        "std": std,
        "iqr": float(np.percentile(values, 75) - np.percentile(values, 25)),
        "ci95": [mean - ci95, mean + ci95]
    }


def paired_wilcoxon(mfo_values, goa_values):
    mfo_values = np.asarray(mfo_values)
    goa_values = np.asarray(goa_values)
    if len(mfo_values) < 2 or len(mfo_values) != len(goa_values):
        return {"applicable": False, "reason": "Requires at least two paired runs"}
    try:
        result = wilcoxon(mfo_values, goa_values)
        return {"applicable": True, "statistic": float(result.statistic),
                "p_value": float(result.pvalue), "significant": bool(result.pvalue < 0.05)}
    except ValueError as exc:
        return {"applicable": False, "reason": str(exc)}
