# Bus Route Application

AI-focused demo that computes road routes from OpenStreetMap data using classic graph search algorithms. Built with FastAPI + Python for the backend and a simple HTML/JS frontend for visualization.

## Highlights
- A* with distance/time weighting.
- Steepest-ascent Hill Climbing and Beam Search (with optional A* fallback).
- OSMnx/NetworkX utilities: snapping GPS points, heuristics, path metrics, simplified polylines.
- FastAPI endpoints for health, live routing, and optional Nominatim autocomplete.

## Tech Stack
- Backend: Python, FastAPI, OSMnx, NetworkX, Geopy
- Frontend: Static HTML/CSS/JS (existing demo assets)

## Quick Start (Backend)
1) Create & activate a virtualenv (Python 3.11+ recommended).
2) Install deps:
   ```bash
   pip install -r backend/requirements.txt
   ```
3) Run the API:
   ```bash
   uvicorn backend.main:app --reload --port 8000
   ```
4) Hit endpoints:
   - `GET /health` → service status
   - `GET /search?q=...&limit=5` → autocomplete (uses Nominatim if enabled)
   - `POST /live` → body matches `backend/api/schemas.py::LiveRequest`, returns routes and polylines

### Env Notes
- OSMnx downloads map data on demand; keep network access enabled.
- Nominatim usage is enabled by default for demos; configure user agent in `backend/config.py`.

## Frontend (optional demo)
Static files live under `frontend/`. You can serve them with any static server or tweak `backend/app.js` (Express) for quick local previews.

## Project Structure
```
backend/         FastAPI app, algorithms, services
frontend/        Demo HTML/CSS/JS (unchanged)
README.md        This guide
```

## Portfolio Talking Points
- Implemented and compared search strategies (A*, hill climbing, beam search) on real map graphs.
- Added reusable graph utilities (snap, heuristics, path metrics, clean polylines) to keep algorithms backend-agnostic.
- Built a lightweight API surface to plug into web or mobile clients.
