from typing import Dict, List, Optional, Tuple
import math

import networkx as nx
import osmnx as ox

from backend.algorithms.types import HeuristicFn, NeighborFn, NodeId
from backend.config import settings

# Cache subgraphs by rounded center and radius
_graph_cache: Dict[Tuple[float, float, int], nx.MultiDiGraph] = {}


def haversine_m(a: Tuple[float, float], b: Tuple[float, float]) -> float:
    """Great-circle distance between two (lat, lng) points in meters."""
    R = 6371000.0
    lat1, lon1 = math.radians(a[0]), math.radians(a[1])
    lat2, lon2 = math.radians(b[0]), math.radians(b[1])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


def _estimate_edge_time(length_m: float, highway: Optional[str]) -> float:
<<<<<<< HEAD
    """Rough travel time estimate (seconds) given length and OSM highway tag."""
=======
    # tốc độ mặc định theo loại đường (m/s)
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa
    speed_map_kph = {
        "motorway": 80,
        "trunk": 60,
        "primary": 45,
        "secondary": 35,
        "tertiary": 30,
        "residential": 25,
        "living_street": 15,
        "service": 15,
    }
    v_kph = speed_map_kph.get(str(highway), 30)
    v_mps = max(v_kph * 1000 / 3600, 1.0)
    return (length_m or 1.0) / v_mps


def load_graph_around(lat: float, lng: float, radius_m: int) -> nx.MultiDiGraph:
<<<<<<< HEAD
    """Download/return a drivable OSM subgraph around the given point."""
=======
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa
    key = (round(lat, 4), round(lng, 4), int(radius_m))
    if key in _graph_cache:
        return _graph_cache[key]

    G = ox.graph_from_point((lat, lng), dist=radius_m, network_type="drive", simplify=True)

    for _u, _v, _k, data in G.edges(keys=True, data=True):
        length = data.get("length")
        if length is None:
            a = (G.nodes[_u]["y"], G.nodes[_u]["x"])
            b = (G.nodes[_v]["y"], G.nodes[_v]["x"])
            length = haversine_m(a, b)
            data["length"] = float(length)

        if "time" not in data:
            highway = data.get("highway")
            if isinstance(highway, list):
                highway = highway[0] if highway else None
            data["time"] = float(_estimate_edge_time(length, highway))

    _graph_cache[key] = G
    return G


def snap_to_graph(G: nx.MultiDiGraph, lat: float, lng: float) -> NodeId:
    """Return the nearest node id for a (lat, lng) coordinate."""
    nearest = ox.distance.nearest_nodes(G, X=[lng], Y=[lat])
    return int(nearest[0])


def neighbors_fn_factory(G: nx.MultiDiGraph) -> NeighborFn:
    def neighbors_fn(node_id: NodeId):
        res: List[tuple] = []
        if node_id not in G:
            return res
        for _, v, _k, data in G.out_edges(node_id, keys=True, data=True):
            dist_m = float(data.get("length", 0.0))
            time_s = float(data.get("time", dist_m / settings.DEFAULT_SPEED_MPS))
            res.append((int(v), dist_m, time_s))
        return res

    return neighbors_fn


def heuristic_factory(G: nx.MultiDiGraph) -> HeuristicFn:
    coords = {int(n): (float(G.nodes[n]["y"]), float(G.nodes[n]["x"])) for n in G.nodes}

    def h(a: NodeId, b: NodeId) -> float:
        return haversine_m(coords[a], coords[b])

    return h


# Chọn cạnh u->v có trọng số nhỏ nhất (theo time hoặc distance) trong đa đồ thị
def _pick_edge_data(G: nx.MultiDiGraph, u: NodeId, v: NodeId, by: str = "time") -> Optional[Dict]:
<<<<<<< HEAD
    """Select a representative edge between u->v (smallest time or length)."""
=======
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa
    if not G.has_node(u) or not G.has_node(v):
        return None
    data_dict = G.get_edge_data(u, v)
    if not data_dict:
        return None
    best_key, best = None, None
    for k, d in data_dict.items():
        length = float(d.get("length", 0.0))
        time_s = float(d.get("time", length / settings.DEFAULT_SPEED_MPS))
        score = time_s if by == "time" else length
        if best is None or score < best[0]:
            best = (score, k, d)
            best_key = k
    return data_dict.get(best_key)


def path_metrics(G: nx.MultiDiGraph, path: List[NodeId]) -> Dict[str, float]:
<<<<<<< HEAD
    """Accumulate length/time along a path using representative edges."""
=======
    # Tính tổng length/time dọc path theo cạnh đại diện u->v.
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa
    if not path or len(path) < 2:
        return {"distance_m": 0.0, "time_s": 0.0}
    total_len = 0.0
    total_time = 0.0
    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        d = _pick_edge_data(G, u, v, by="time")
        if not d:
            a = (G.nodes[u]["y"], G.nodes[u]["x"])
            b = (G.nodes[v]["y"], G.nodes[v]["x"])
            total_len += haversine_m(a, b)
            total_time += haversine_m(a, b) / settings.DEFAULT_SPEED_MPS
        else:
            total_len += float(d.get("length", 0.0))
            total_time += float(d.get("time", 0.0))
    return {"distance_m": float(total_len), "time_s": float(total_time)}

<<<<<<< HEAD

def path_to_clean_polyline(
    G: nx.MultiDiGraph, path: List[NodeId], simplify_tolerance_m: float = 5.0
) -> List[Tuple[float, float]]:
    """Convert a path of node ids to a simplified (lat, lng) polyline."""
    if not path:
        return []
    if len(path) == 1:
        n = path[0]
        return [(float(G.nodes[n]["y"]), float(G.nodes[n]["x"]))]
=======
# Chuyển đổi path thành polyline
def path_to_clean_polyline(G: nx.MultiDiGraph, path: List[NodeId], simplify_tolerance_m: float = 5.0) -> List[Tuple[float, float]]:
    if not path or len(path) < 2:
        # path 1 điểm: vẫn trả toạ độ node để FE có gì đó hiển thị
        return [(float(G.nodes[path[0]]["y"]), float(G.nodes[path[0]]["x"]))] if path else []
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa

    coords: List[Tuple[float, float]] = []
    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        ed = _pick_edge_data(G, u, v, by="time")
        if ed and ("geometry" in ed and ed["geometry"] is not None):
            line = ed["geometry"]
            seg = [(float(y), float(x)) for (x, y) in list(line.coords)]
        else:
            seg = [
                (float(G.nodes[u]["y"]), float(G.nodes[u]["x"])),
                (float(G.nodes[v]["y"]), float(G.nodes[v]["x"])),
            ]
        if not coords:
            coords.extend(seg)
        else:
            coords.extend(seg[1:] if coords[-1] == seg[0] else seg)

<<<<<<< HEAD
=======
    # đơn giản hoá polyline
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa
    if len(coords) <= 2 or simplify_tolerance_m <= 0:
        return coords

    simplified: List[Tuple[float, float]] = [coords[0]]
    prev = coords[0]
    for point in coords[1:-1]:
        if haversine_m(prev, point) >= simplify_tolerance_m:
            simplified.append(point)
            prev = point
    simplified.append(coords[-1])
    return simplified


def graph_stats(G: nx.MultiDiGraph) -> Dict:
    return {"nodes": G.number_of_nodes(), "edges": G.number_of_edges()}
