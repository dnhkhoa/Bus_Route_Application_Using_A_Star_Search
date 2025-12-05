"""Common typing helpers for graph search algorithms."""
from typing import Callable, List, Tuple, TypedDict

NodeId = int
Neighbor = Tuple[NodeId, float, float]  # (neighbor_id, distance_m, time_s)
NeighborFn = Callable[[NodeId], List[Neighbor]]
HeuristicFn = Callable[[NodeId, NodeId], float]


class SearchResult(TypedDict, total=False):
    path: List[NodeId]
    cost: float
    best_cost: float
    path_cost: float
    distance_m: float
    time_s: float
    weight_mode: str
    expanded: int
    runtime_ms: int
    reason: str
