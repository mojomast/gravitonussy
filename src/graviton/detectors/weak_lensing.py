"""Weak lensing mass reconstruction detector."""
import math
from typing import Dict, List


def reconstruct_mass(
    modules: List[str],
    visible_mass: Dict[str, int],
    test_refs: Dict[str, int],
    doc_refs: Dict[str, int],
    grid_res: int = 8,
):
    # Map modules to grid by (test_refs, doc_refs)
    grid = [[0.0 for _ in range(grid_res)] for _ in range(grid_res)]
    max_kappa = 0.0
    max_loc = (0, 0)

    for m in modules:
        cov = min(test_refs.get(m, 0) / 5.0, 1.0)
        docs = min(doc_refs.get(m, 0) / 3.0, 1.0)
        calls = min(visible_mass.get(m, 0) / 20.0, 1.0)
        ix = int(cov * (grid_res - 1))
        iy = int(docs * (grid_res - 1))
        kappa = (cov + docs) * (1.0 - calls + 0.1)
        grid[iy][ix] += kappa
        if kappa > max_kappa:
            max_kappa = kappa
            max_loc = (ix, iy)

    return {
        "grid": grid,
        "max_kappa": round(max_kappa, 3),
        "max_location": max_loc,
    }
