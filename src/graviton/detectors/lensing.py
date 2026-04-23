"""Gravitational lensing detector."""
import math
import statistics
from typing import Dict, List


def shortest_path_len(graph: Dict[str, List[str]], start: str, end: str) -> float:
    visited = {start: 0}
    queue = [start]
    for node in queue:
        for nb in graph.get(node, []):
            if nb == end:
                return visited[node] + 1
            if nb not in visited:
                visited[nb] = visited[node] + 1
                queue.append(nb)
    return float("inf")


def compute_lensing(graph: Dict[str, List[str]], visible_mass: Dict[str, int]):
    nodes = list(graph.keys())
    n = len(nodes)
    mean_deg = sum(len(v) for v in graph.values()) / n if n else 1.0

    kappa = {}
    shear = {}
    for node in nodes:
        deg = len(graph[node])
        kappa[node] = (deg - mean_deg) / mean_deg if mean_deg else 0.0

        neighbors = graph[node]
        if len(neighbors) < 3:
            shear[node] = 0.0
            continue
        dists = []
        for i, a in enumerate(neighbors):
            for b in neighbors[i + 1 :]:
                d = shortest_path_len(graph, a, b)
                if d != float("inf"):
                    dists.append(d)
        if not dists:
            shear[node] = 0.0
            continue
        avg = statistics.mean(dists)
        var = statistics.variance(dists) if len(dists) > 1 else 0.0
        shear[node] = math.sqrt(var) / (avg + 1e-6)

    return kappa, shear
