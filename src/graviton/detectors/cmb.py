"""CMB anisotropy power spectrum detector."""
import math
import statistics
from typing import Dict, List


def compute_metrics(source: str) -> Dict[str, float]:
    lines = source.splitlines()
    n_lines = len(lines)
    lengths = [len(l) for l in lines]
    var_len = statistics.variance(lengths) if len(lengths) > 1 else 0.0
    imports = sum(1 for l in lines if l.strip().startswith(("import ", "from ")))
    return {
        "line_var": var_len,
        "imports": imports,
        "lines": n_lines,
    }


def angular_power_spectrum(metric_field: List[float]):
    n = len(metric_field)
    if n < 2:
        return []
    mean = statistics.mean(metric_field)
    delta = [x - mean for x in metric_field]
    c_ell = []
    for ell in range(1, n // 2):
        total = 0.0
        for i, di in enumerate(delta):
            for j, dj in enumerate(delta):
                angle = 2 * math.pi * abs(i - j) / n
                total += di * dj * math.cos(ell * angle)
        c_ell.append(total / (n ** 2))
    return c_ell


def detect_cmb(modules: List[str], files: Dict[str, str]):
    metric_field = []
    for m in modules:
        metrics = compute_metrics(files.get(m, ""))
        composite = metrics["line_var"] + metrics["imports"] * 5.0 + metrics["lines"] * 0.1
        metric_field.append(composite)

    spectrum = angular_power_spectrum(metric_field)
    if not spectrum:
        return []

    mean_pow = statistics.mean([abs(x) for x in spectrum])
    std_pow = statistics.stdev([abs(x) for x in spectrum]) if len(spectrum) > 1 else 1.0

    peaks = []
    for ell, power in enumerate(spectrum, start=1):
        sigma = (abs(power) - mean_pow) / std_pow if std_pow else 0.0
        if sigma > 1.5:
            module_idx = min(ell, len(modules) - 1)
            peaks.append({
                "ell": ell,
                "power": round(power, 3),
                "sigma": round(sigma, 2),
                "module": modules[module_idx],
            })
    return peaks
