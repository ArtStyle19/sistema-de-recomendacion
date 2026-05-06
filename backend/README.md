# Backend FastAPI

API para recomendaciones colaborativas con MovieLens real.

## Ejecutar

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Endpoints Principales

- `GET /health`
- `GET /dataset/summary`
- `GET /users`
- `GET /users/{user_id}/ratings`
- `GET /movies/search?q=`
- `GET /movies/{movie_id}/similar`
- `GET /recommendations/memory/user-user/{user_id}`
- `GET /recommendations/memory/item-item/{user_id}`
- `POST /model/train`
- `GET /model/status`
- `GET /model/metrics`
- `GET /recommendations/model/{user_id}`
- `GET /comparison/{user_id}`

## Dataset

Por defecto carga `../dataset`. Para cambiar la ruta:

```bash
DATASET_DIR=/ruta/a/dataset uvicorn app.main:app --reload --port 8000
```
