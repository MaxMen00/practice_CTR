import math
import statistics
from typing import Sequence


def percentile(values: Sequence[float], percent: float) -> float:
    if not values:
        return 0.0
    if len(values) == 1:
        return float(values[0])

    sorted_values = sorted(values)
    rank = (len(sorted_values) - 1) * percent / 100
    lower = math.floor(rank)
    upper = math.ceil(rank)
    if lower == upper:
        return float(sorted_values[int(rank)])

    weight = rank - lower
    return float(
        sorted_values[lower] * (1 - weight) + sorted_values[upper] * weight
    )


def compute_case_cost_stats(costs: Sequence[float]) -> dict[str, float]:
    if not costs:
        return {
            "median": 0.0,
            "mean": 0.0,
            "stdev": 0.0,
            "q1": 0.0,
            "q3": 0.0,
            "iqr": 0.0,
            "iqr_upper_bound": 0.0,
            "percentile_75": 0.0,
            "percentile_95": 0.0,
        }

    median = statistics.median(costs)
    mean = statistics.mean(costs)
    stdev = statistics.stdev(costs) if len(costs) > 1 else 0.0

    if len(costs) >= 4:
        q1, _, q3 = statistics.quantiles(costs, n=4)
    else:
        q1 = min(costs)
        q3 = max(costs)

    iqr = q3 - q1
    iqr_upper_bound = q3 + 1.5 * iqr

    return {
        "median": float(median),
        "mean": float(mean),
        "stdev": float(stdev),
        "q1": float(q1),
        "q3": float(q3),
        "iqr": float(iqr),
        "iqr_upper_bound": float(iqr_upper_bound),
        "percentile_75": percentile(costs, 75),
        "percentile_95": percentile(costs, 95),
    }


def z_score(value: float, mean: float, stdev: float) -> float:
    if stdev == 0:
        return 0.0
    return (value - mean) / stdev
