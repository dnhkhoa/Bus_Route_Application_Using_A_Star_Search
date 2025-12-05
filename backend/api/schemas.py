from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field

AlgName = Literal["a_star", "hill_climbing", "beam_hc"]


class LiveRequest(BaseModel):
    start_lat: float
    start_lng: float
    goal_lat: float
    goal_lng: float
    radius: int = Field(default=3000, ge=500, le=15000)
    restarts: int = 5
    max_steps: int = 200
    algos: List[AlgName] = ["a_star", "hill_climbing"]
    weight: Literal["distance", "time"] = "distance"


class SearchResponseItem(BaseModel):
    name: str
    lat: float
    lng: float


class LiveResponse(BaseModel):
    a_star: Optional[Dict] = None
    hill_climbing: Optional[Dict] = None
    beam_hc: Optional[Dict] = None
    graph_stats: Dict
    polyline: Dict[str, List[List[float]]]
    weight: str
