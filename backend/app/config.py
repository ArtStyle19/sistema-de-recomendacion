from __future__ import annotations

import os
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_DIR = BACKEND_DIR.parent
DATASET_DIR = Path(os.getenv("DATASET_DIR", PROJECT_DIR / "dataset")).resolve()

RATINGS_FILE = DATASET_DIR / "ratings.csv"
MOVIES_FILE = DATASET_DIR / "movies.csv"
TAGS_FILE = DATASET_DIR / "tags.csv"
LINKS_FILE = DATASET_DIR / "links.csv"

API_TITLE = "Sistema de Recomendacion Colaborativa"
API_DESCRIPTION = "API para recomendaciones MovieLens basadas en memoria y modelo."
API_VERSION = "1.0.0"

MIN_RATING = 0.5
MAX_RATING = 5.0
