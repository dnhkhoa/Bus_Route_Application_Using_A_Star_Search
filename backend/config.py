<<<<<<< HEAD
﻿from pydantic_settings import BaseSettings


=======
from pydantic_settings import BaseSettings
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa
class Settings(BaseSettings):
    APP_NAME: str = "Bus Route HC & A* API"
    APP_VERSION: str = "2.0.0"
    CORS_ALLOW_ORIGINS: list[str] = ["*"]

    DEFAULT_RADIUS_M: int = 3000
<<<<<<< HEAD
    DEFAULT_SPEED_MPS: float = 8.33  # ~30 km/h fallback speed

    # Allow Nominatim geocoding in dev/demo environments
=======
    # Tốc độ mặc định khi thiếu dữ liệu (m/s)
    DEFAULT_SPEED_MPS: float = 8.33
    # Cho phép dùng Nominatim (geocode/autocomplete)
>>>>>>> 0d2d4c5308c9e85180ea6f3ffb85e9e23102cefa
    ALLOW_NOMINATIM: bool = True
    NOMINATIM_USER_AGENT: str = "bus-route-app/1.0 (edu)"


settings = Settings()
