from typing import Dict, List, Tuple

from geopy.geocoders import Nominatim

from backend.config import settings

_geocoder = None
if settings.ALLOW_NOMINATIM:
    _geocoder = Nominatim(user_agent=settings.NOMINATIM_USER_AGENT, timeout=5)


def geocode(text: str) -> Tuple[float, float] | None:
    if not _geocoder:
        return None
    try:
        loc = _geocoder.geocode(text, addressdetails=False, language="en", country_codes="vn")
        if loc:
            return float(loc.latitude), float(loc.longitude)
    except Exception:
        return None
    return None


def autocomplete_hcm(q: str, limit: int = 5) -> List[Dict]:
<<<<<<< HEAD
    out: List[Dict] = []
=======
    out = []
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa
    if not _geocoder or not q:
        return out
    try:
        results = _geocoder.geocode(
            q, addressdetails=False, language="en", country_codes="vn", limit=limit, exactly_one=False
        )
        if not results:
            return out
        for r in results[:limit]:
            out.append({"name": r.address, "lat": float(r.latitude), "lng": float(r.longitude)})
    except Exception:
        return out
    return out
