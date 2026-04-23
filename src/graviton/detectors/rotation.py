"""Galactic rotation curve detector."""
import math
from collections import defaultdict
from typing import Dict, List


def rotation_curve(graph: Dict[str, List[str]], visible_mass: Dict[str, int], root: str):
    # Build reverse graph: who imports whom (children in dependency tree)
    rev = defaultdict(list)
    for src, dsts in graph.items():
        for d in dsts:
            rev[d].append(src)

    # BFS from root using reverse graph (find all modules that depend on root, directly or indirectly)
    dist = {root: 0}
    queue = [root]
    for node in queue:
        for nb in rev.get(node, []):
            if nb not in dist:
                dist[nb] = dist[node] + 1
                queue.append(nb)

    # Ensure all modules are in dist (some may be unreachable if isolated)
    for m in graph:
        if m not in dist:
            dist[m] = max(dist.values()) + 1 if dist else 0

    results = []
    for node, r in dist.items():
        mass = visible_mass.get(node, 1)
        velocity = len(graph.get(node, [])) + len(rev.get(node, []))
        keplerian = math.sqrt(mass / (r + 1))
        results.append({
            "module": node,
            "radius": r,
            "velocity": velocity,
            "keplerian": keplerian,
            "anomaly": velocity > keplerian * 2.0,
        })
    return sorted(results, key=lambda t: t["radius"])
