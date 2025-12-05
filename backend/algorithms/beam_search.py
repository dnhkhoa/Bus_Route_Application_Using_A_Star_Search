<<<<<<< HEAD
﻿import heapq
import time
from typing import Dict, List, Set, Tuple

from backend.algorithms.a_star import a_star
from backend.algorithms.types import HeuristicFn, NeighborFn, NodeId, SearchResult
from backend.config import settings

=======
import time
import heapq
from typing import Callable, Dict, List, Tuple

from backend.config import settings
from backend.algorithms.a_star import a_star

NodeId = int
NeighborFn = Callable[[NodeId], List[Tuple[NodeId, float, float]]]  # yields (neighbor_id, distance_m, time_s)
HeuristicFn = Callable[[NodeId, NodeId], float]

>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa

def beam_search(
    start: NodeId,
    goal: NodeId,
    neighbors_fn: NeighborFn,
    heuristic_fn: HeuristicFn,
<<<<<<< HEAD
    weight_mode: str = "distance",
    beam_width: int = 7,
    max_steps: int = 800,
    alpha: float = 0.05,
    fallback_astar: bool = True,
    prune_per_node: bool = True,
) -> SearchResult:
    """Beam search that keeps the top frontier and can fall back to A*."""
    t0 = time.perf_counter()
    use_time = weight_mode != "distance"

    def h_cost(nid: NodeId) -> float:
        dist_m = float(heuristic_fn(nid, goal))
        if use_time:
            return dist_m / max(settings.DEFAULT_SPEED_MPS, 0.1)
        return dist_m
=======
    weight_mode: str = "distance",  # "distance" | "time"
    beam_width: int = 7,
    max_steps: int = 800,
    alpha: float = 0.05,  # controls how strongly the heuristic influences f = g + alpha * h
    fallback_astar: bool = True,  # optionally run A* when the beam stops without reaching the goal
    prune_per_node: bool = True,  # keep only the best candidate per node during pruning
) -> Dict:
    
    t0 = time.perf_counter()
    take_time = weight_mode != "distance"  # interpret edges by travel time when requested

    def h_cost(nid: NodeId) -> float:
        d_m = float(heuristic_fn(nid, goal))
        if take_time:
            # convert distance heuristic to seconds using a default cruise speed
            return d_m / max(settings.DEFAULT_SPEED_MPS, 0.1)
        return d_m
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa

    def step_cost(dist_m: float, time_s: float) -> float:
        return float(time_s if use_time else dist_m)

    if start == goal:
        dt = int((time.perf_counter() - t0) * 1000)
        return {"path": [start], "cost": 0.0, "expanded": 0, "runtime_ms": dt, "reason": "ok"}

<<<<<<< HEAD
    candidates: List[Tuple[NodeId, float, List[NodeId], Set[NodeId]]] = [
        (start, 0.0, [start], {start})
    ]
    expanded = 0
    best_seen: Tuple[float, float, List[NodeId]] = (h_cost(start), 0.0, [start])
=======
    # candidate: (node, g_cost, path_so_far, visited_nodes)
    candidates: List[Tuple[NodeId, float, List[NodeId], set]] = [(start, 0.0, [start], {start})]
    expanded = 0

    # track the most promising partial path so it can be returned if the beam exhausts its budget
    best_seen: Tuple[float, float, List[NodeId]] = (h_cost(start), 0.0, [start])  # (h, g, path)
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa

    for _ in range(max_steps):
        next_heap: List[Tuple[float, NodeId, float, List[NodeId], Set[NodeId]]] = []

        for node, g, path, seen in candidates:
            if node == goal:
                dt = int((time.perf_counter() - t0) * 1000)
                return {"path": path, "cost": g, "expanded": expanded, "runtime_ms": dt, "reason": "ok"}

            nbrs = neighbors_fn(node)
            expanded += 1
            if not nbrs:
<<<<<<< HEAD
                continue

            for nid, dist_m, time_s in nbrs:
                if nid in seen:
=======
                continue  # no outgoing edges, skip this branch

            for nid, dist_m, time_s in nbrs:
                if nid in seen:  # avoid cycles within the current partial path
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa
                    continue
                inc = step_cost(dist_m, time_s)
                if inc < 0:
                    continue

                g2 = g + inc
                h2 = h_cost(nid)
                f2 = g2 + alpha * h2
                next_heap.append((f2, nid, g2, path + [nid], seen | {nid}))

<<<<<<< HEAD
=======
                # remember the candidate that appears closest to the goal according to the heuristic
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa
                if h2 < best_seen[0]:
                    best_seen = (h2, g2, path + [nid])

        if not next_heap:
            break

<<<<<<< HEAD
        if prune_per_node:
            pruned: Dict[NodeId, Tuple[float, float, List[NodeId], Set[NodeId]]] = {}
            for f2, nid, g2, p2, s2 in next_heap:
                cur = pruned.get(nid)
                if cur is None or g2 < cur[1]:
                    pruned[nid] = (f2, g2, p2, s2)
            next_heap = [(f, nid, g2, p2, s2) for nid, (f, g2, p2, s2) in pruned.items()]

        heapq.heapify(next_heap)
=======
        # prune: keep the lowest g candidate for each node before the beam selection
        if prune_per_node:
            picked: Dict[NodeId, Tuple[float, float, List[NodeId], set]] = {}
            for f2, nid, g2, p2, s2 in new_list:
                cur = picked.get(nid)
                if cur is None or g2 < cur[1]:
                    picked[nid] = (f2, g2, p2, s2)
            new_list = [(f, nid, g2, p2, s2) for nid, (f, g2, p2, s2) in picked.items()]

        # choose the top-K candidates with the lowest f score
        heapq.heapify(new_list)
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa
        candidates = []
        for _ in range(min(beam_width, len(next_heap))):
            f2, nid, g2, p2, s2 = heapq.heappop(next_heap)
            candidates.append((nid, g2, p2, s2))
<<<<<<< HEAD
=======

        # quick goal check after pruning to exit early
        for nid, g2, p2, _ in candidates:
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa
            if nid == goal:
                dt = int((time.perf_counter() - t0) * 1000)
                return {"path": p2, "cost": g2, "expanded": expanded, "runtime_ms": dt, "reason": "ok"}

<<<<<<< HEAD
=======
    # exceeded the step budget without reaching the goal
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa
    dt = int((time.perf_counter() - t0) * 1000)

    if candidates:
        # return the candidate whose f score looks best among the remaining beam
        nid, g2, p2, _ = min(candidates, key=lambda it: it[1] + alpha * h_cost(it[0]))
        partial: SearchResult = {
            "path": p2,
            "cost": g2,
            "expanded": expanded,
            "runtime_ms": dt,
            "reason": "incomplete",
        }
    else:
<<<<<<< HEAD
        partial = {
            "path": best_seen[2] if best_seen[2] else [],
            "cost": best_seen[1],
            "expanded": expanded,
            "runtime_ms": dt,
            "reason": "incomplete",
        }

=======
        # fall back to the best partial path seen so far
        partial = {"path": best_seen[2] if best_seen[2] else [], "cost": best_seen[1], "expanded": expanded, "runtime_ms": dt, "reason": "incomplete"}

    # Run A* as a safety net when requested so the caller always gets a completed route if possible
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa
    if fallback_astar:
        t1 = time.perf_counter()
        ast = a_star(start, goal, neighbors_fn, heuristic_fn, weight_mode=weight_mode)
        if ast.get("path"):
            dt2 = dt + int((time.perf_counter() - t1) * 1000)
            return {
                "path": ast["path"],
                "cost": ast.get("cost", ast.get("g_cost", 0.0)),
                "expanded": expanded + int(ast.get("expanded", 0)),
                "runtime_ms": dt2,
                "reason": "fallback_astar",
            }

    return partial
