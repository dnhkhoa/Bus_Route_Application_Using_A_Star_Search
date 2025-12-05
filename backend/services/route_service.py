from typing import Dict, List

from backend.algorithms.a_star import a_star
<<<<<<< HEAD
from backend.algorithms.beam_search import beam_search
from backend.algorithms.hill_climbing import hill_climbing
from backend.algorithms.types import SearchResult
=======

from backend.algorithms.beam_search import beam_search
from backend.services.graph_service import (
    load_graph_around, snap_to_graph, neighbors_fn_factory, heuristic_factory,
    graph_stats, haversine_m, path_metrics, path_to_clean_polyline
)
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa
from backend.config import settings
from backend.services.graph_service import (
    graph_stats,
    haversine_m,
    heuristic_factory,
    load_graph_around,
    neighbors_fn_factory,
    path_metrics,
    path_to_clean_polyline,
    snap_to_graph,
)


def _prepare_graph(start_lat: float, start_lng: float, goal_lat: float, goal_lng: float, radius: int):
    mid_lat = (start_lat + goal_lat) / 2
    mid_lng = (start_lng + goal_lng) / 2
    dsg = haversine_m((start_lat, start_lng), (goal_lat, goal_lng))
    pad = min(max(int(dsg * 0.6), radius), 10000)
    return load_graph_around(mid_lat, mid_lng, max(radius, pad))


def _enrich_result(graph, algo_key: str, result: SearchResult, weight: str, polyline_store: Dict) -> SearchResult:
    if result.get("path"):
        metrics = path_metrics(graph, result["path"])
        result["distance_m"] = metrics["distance_m"]
        result["time_s"] = metrics["time_s"]
        polyline_store[algo_key] = path_to_clean_polyline(graph, result["path"], simplify_tolerance_m=5.0)
    else:
        result["distance_m"] = None
        result["time_s"] = None
        polyline_store[algo_key] = []
    result["weight_mode"] = weight
    return result


def compute_routes(payload: Dict) -> Dict:
    start_lat = float(payload["start_lat"])
    start_lng = float(payload["start_lng"])
    goal_lat = float(payload["goal_lat"])
    goal_lng = float(payload["goal_lng"])
    radius = int(payload.get("radius", settings.DEFAULT_RADIUS_M))
    max_steps = int(payload.get("max_steps", 200))
    algos: List[str] = payload.get("algos", ["a_star", "hill_climbing"])
    weight = payload.get("weight", "distance")

    graph = _prepare_graph(start_lat, start_lng, goal_lat, goal_lng, radius)
    start_id = snap_to_graph(graph, start_lat, start_lng)
    goal_id = snap_to_graph(graph, goal_lat, goal_lng)

    neighbors_fn = neighbors_fn_factory(graph)
    heuristic_fn = heuristic_factory(graph)

    response: Dict = {"graph_stats": graph_stats(graph), "polyline": {}, "weight": weight}

<<<<<<< HEAD
=======
    out: Dict = {"graph_stats": graph_stats(G), "polyline": {}, "weight": weight}
    # A*
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa
    if "a_star" in algos:
        result = a_star(start_id, goal_id, neighbors_fn, heuristic_fn, weight_mode=weight)
        response["a_star"] = _enrich_result(graph, "a_star", result, weight, response["polyline"])

    if "hill_climbing" in algos:
        result = hill_climbing(start_id, goal_id, neighbors_fn, heuristic_fn, max_steps=max_steps, weight_mode=weight)
        response["hill_climbing"] = _enrich_result(graph, "hill_climbing", result, weight, response["polyline"])

<<<<<<< HEAD
=======

    # Beam Search
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa
    if "beam_hc" in algos:
        beam_width = int(payload.get("beam_width", 7))
        max_steps_beam = int(payload.get("beam_max_steps", 800))
        alpha = float(payload.get("beam_alpha", 0.05))
        result = beam_search(
            start_id,
            goal_id,
            neighbors_fn,
            heuristic_fn,
            weight_mode=weight,
            beam_width=beam_width,
            max_steps=max_steps_beam,
            alpha=alpha,
            fallback_astar=True,
        )
        response["beam_hc"] = _enrich_result(graph, "beam_hc", result, weight, response["polyline"])

    return response
