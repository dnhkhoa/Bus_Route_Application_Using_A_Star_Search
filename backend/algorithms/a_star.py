import heapq
<<<<<<< HEAD
import time
from typing import Dict, List, Tuple

from backend.algorithms.types import HeuristicFn, NeighborFn, NodeId, SearchResult

=======
from typing import Callable, Dict, List, Tuple

NodeId = int
NeighborFn = Callable[[NodeId], List[Tuple[NodeId, float, float]]]  # (neighbor_id, distance_m, time_s)
HeuristicFn = Callable[[NodeId, NodeId], float]
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa


def a_star(
    start: NodeId,
    goal: NodeId,
    neighbors_fn: NeighborFn,
    heuristic_fn: HeuristicFn,
<<<<<<< HEAD
    weight_mode: str = "distance",
) -> SearchResult:
    """Classic A* search over a directed graph with edge length/time metadata."""
=======
    weight_mode: str = "distance",  # "distance" | "time"
) -> Dict:
    #Run the A* search on a weighted graph using either distance (meters) or time (seconds).
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa
    t0 = time.perf_counter()
    use_time = weight_mode != "distance"

    if start == goal:
        return {
            "path": [start],
            "cost": 0.0,
            "expanded": 0,
            "runtime_ms": 0,
            "reason": "ok",
        }

<<<<<<< HEAD
    g_score: Dict[NodeId, float] = {start: 0.0}
    came_from: Dict[NodeId, NodeId] = {}

    start_f = float(heuristic_fn(start, goal))
    open_heap: List[Tuple[float, NodeId]] = [(start_f, start)]
=======
    # g_score keeps the current best cost from start to each visited node
    g_score: Dict[NodeId, float] = {start: 0.0}
    # f_score = g + h for each node
    f_score: Dict[NodeId, float] = {start: heuristic_fn(start, goal)}
    came_from: Dict[NodeId, NodeId] = {}

    # nodes scheduled for expansion, ordered by their f_score
    open_heap: List[Tuple[float, NodeId]] = [(f_score[start], start)]
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa
    in_open: Dict[NodeId, bool] = {start: True}
    expanded = 0
<<<<<<< HEAD

    def step_cost(dist_m: float, time_s: float) -> float:
        return float(time_s if use_time else dist_m)
=======
    weight_idx = 1 if weight_mode == "distance" else 2  # index in neighbor tuple for the chosen weight
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa

    while open_heap:
        _, current = heapq.heappop(open_heap)
        in_open[current] = False

        if current == goal:
<<<<<<< HEAD
=======
            # reconstruct the path by following parent pointers backward
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa
            path = [current]
            while current in came_from:
                current = came_from[current]
                path.append(current)
            path.reverse()
            dt_ms = int((time.perf_counter() - t0) * 1000)
            return {
                "path": path,
                "cost": float(g_score[path[-1]]),
                "expanded": expanded,
                "runtime_ms": dt_ms,
                "reason": "ok",
            }

        expanded += 1
        for nbr, dist_m, time_s in neighbors_fn(current):
            c = step_cost(dist_m, time_s)
            if c < 0:
                continue
            tentative_g = g_score[current] + c
            if tentative_g < g_score.get(nbr, float("inf")):
                came_from[nbr] = current
                g_score[nbr] = tentative_g
                h = float(heuristic_fn(nbr, goal))
                f = tentative_g + h
                if not in_open.get(nbr, False):
                    heapq.heappush(open_heap, (f, nbr))
                    in_open[nbr] = True

    dt_ms = int((time.perf_counter() - t0) * 1000)
    return {
        "path": [],
        "cost": float("inf"),
        "expanded": expanded,
        "runtime_ms": dt_ms,
        "reason": "no_path",
    }
