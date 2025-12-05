import time
from typing import List, Optional

from backend.algorithms.types import HeuristicFn, NeighborFn, NodeId, SearchResult


def hill_climbing(
    start: NodeId,
    goal: NodeId,
    neighbors_fn: NeighborFn,
    heuristic_fn: HeuristicFn,
    max_steps: int = 600,
    weight_mode: str = "distance",
) -> SearchResult:
    """Simple steepest-ascent hill climbing using the provided heuristic."""
    t0 = time.perf_counter()

    if start == goal:
        return {
            "path": [start],
            "best_cost": 0.0,
            "path_cost": 0.0,
            "expanded": 0,
            "runtime_ms": 0,
            "reason": "ok",
        }

    def step_cost(dist_m: float, time_s: float) -> float:
        return float(time_s if weight_mode != "distance" else dist_m)

    current = start
    path: List[NodeId] = [current]
    path_cost = 0.0
    expanded = 0

    for _ in range(max_steps):
        if current == goal:
            dt_ms = int((time.perf_counter() - t0) * 1000)
            return {
                "path": path,
                "best_cost": 0.0,
                "path_cost": path_cost,
                "expanded": expanded,
                "runtime_ms": dt_ms,
                "reason": "ok",
            }

        cur_h = float(heuristic_fn(current, goal))
        nbrs = neighbors_fn(current)
        expanded += 1
        if not nbrs:
            break

        best_nbr: Optional[NodeId] = None
        best_h = cur_h
        best_inc: Optional[float] = None
        for nid, dist_m, time_s in nbrs:
            h = float(heuristic_fn(nid, goal))
            if h < best_h - 1e-9:
                best_h = h
                best_nbr = nid
                best_inc = step_cost(dist_m, time_s)

        if best_nbr is None:
            dt_ms = int((time.perf_counter() - t0) * 1000)
            return {
                "path": path,
                "best_cost": cur_h,
                "path_cost": path_cost,
                "expanded": expanded,
                "runtime_ms": dt_ms,
                "reason": "local_optimum" if len(path) > 1 else "plateau",
            }

        path_cost += float(best_inc if best_inc is not None else 0.0)
        current = best_nbr
        path.append(current)

    dt_ms = int((time.perf_counter() - t0) * 1000)
    return {
        "path": path,
        "best_cost": float(heuristic_fn(current, goal)),
        "path_cost": path_cost,
        "expanded": expanded,
        "runtime_ms": dt_ms,
        "reason": "max_steps",
    }
