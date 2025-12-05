<<<<<<< HEAD
﻿"""FastAPI route definitions."""
from typing import Dict, List

=======
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa
from fastapi import APIRouter, HTTPException, Query

<<<<<<< HEAD
from backend.api.schemas import LiveRequest, LiveResponse, SearchResponseItem
from backend.services.route_service import compute_routes
from backend.services.search_service import autocomplete_hcm

router = APIRouter()


=======
class LiveRequest(BaseModel):
    start_lat: float
    start_lng: float
    goal_lat: float
    goal_lng: float
    radius: int = Field(default=3000, ge=500, le=15000)
    restarts: int = 5
    max_steps: int = 200
    algos: List[str] = ["a_star", "beam"]
   # ["a_star","beam"]
    weight: str = "distance"                         # "distance" | "time"

class SearchResponseItem(BaseModel):
    name: str
    lat: float
    lng: float


router = APIRouter()

# Handlers
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa
@router.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}

<<<<<<< HEAD

@router.get("/search", response_model=List[SearchResponseItem])
def search(q: str = Query(..., min_length=2), limit: int = Query(5, ge=1, le=10)):
    return autocomplete_hcm(q, limit=limit)


@router.post("/live", response_model=LiveResponse)
def live(req: LiveRequest):
    try:
        return compute_routes(req.model_dump())
    except Exception as exc:  # pragma: no cover - surfaced to client
        raise HTTPException(status_code=500, detail=str(exc)) from exc
=======
# Trả về mảng rỗng để tránh lỗi khi chưa triển khai search_service
@router.get("/search", response_model=List[SearchResponseItem])
def search(q: str = Query(..., min_length=2), limit: int = 5):
    # TODO: gọi Nominatim/OSM nếu muốn
    return []

# gọi service tính đường
@router.post("/live")
def live(req: LiveRequest):
    try:
        # import bên trong handler
        from backend.services.route_service import compute_routes
        result: Dict = compute_routes(req.model_dump())
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa
