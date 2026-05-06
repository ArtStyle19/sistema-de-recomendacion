from __future__ import annotations

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from . import config
from .model_recommender import ModelNotTrainedError
from .schemas import (
    ComparisonResponse,
    DatasetSummary,
    HealthResponse,
    MemoryItemItemResponse,
    MemoryUserUserResponse,
    ModelMetrics,
    ModelRecommendationResponse,
    ModelStatus,
    ModelTrainRequest,
    MovieInfo,
    RatingInfo,
    SimilarMovieResponse,
    UserInfo,
)
from .services import service


app = FastAPI(
    title=config.API_TITLE,
    description=config.API_DESCRIPTION,
    version=config.API_VERSION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
        "http://app.guillermo.pe",
        "https://app.guillermo.pe",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _not_found(message: str) -> HTTPException:
    return HTTPException(status_code=404, detail=message)


@app.get("/health", response_model=HealthResponse)
def health() -> dict[str, object]:
    return {
        "status": "ok",
        "dataset_loaded": True,
        "model_trained": service.model.trained,
    }


@app.get("/dataset/summary", response_model=DatasetSummary)
def dataset_summary() -> dict[str, object]:
    return service.data.summary()


@app.get("/users", response_model=list[UserInfo])
def users() -> list[dict[str, object]]:
    return service.data.users()


@app.get("/users/{user_id}/ratings", response_model=list[RatingInfo])
def user_ratings(
    user_id: int,
    limit: int = Query(default=25, ge=1, le=100),
) -> list[dict[str, object]]:
    try:
        return service.data.get_user_ratings(user_id, limit=limit)
    except KeyError as exc:
        raise _not_found(str(exc)) from exc


@app.get("/movies/search", response_model=list[MovieInfo])
def search_movies(
    q: str = Query(default=""),
    limit: int = Query(default=12, ge=1, le=50),
) -> list[dict[str, object]]:
    return service.data.search_movies(q, limit=limit)


@app.get("/movies/{movie_id}/similar", response_model=SimilarMovieResponse)
def similar_movies(
    movie_id: int,
    top_n: int = Query(default=10, ge=1, le=30),
    min_overlap: int = Query(default=3, ge=1, le=30),
) -> dict[str, object]:
    try:
        return service.memory.similar_movies(movie_id, top_n=top_n, min_overlap=min_overlap)
    except KeyError as exc:
        raise _not_found(str(exc)) from exc


@app.get("/movies/{movie_id}", response_model=MovieInfo)
def movie(movie_id: int) -> dict[str, object]:
    result = service.data.get_movie(movie_id)
    if result is None:
        raise _not_found(f"No existe la pelicula {movie_id} en el dataset.")
    return result


@app.get("/recommendations/memory/user-user/{user_id}", response_model=MemoryUserUserResponse)
def memory_user_user(
    user_id: int,
    top_n: int = Query(default=10, ge=1, le=30),
    neighbors: int = Query(default=24, ge=1, le=80),
    min_overlap: int = Query(default=3, ge=1, le=40),
) -> dict[str, object]:
    try:
        return service.memory.recommend_user_user(
            user_id,
            top_n=top_n,
            neighbor_limit=neighbors,
            min_overlap=min_overlap,
        )
    except KeyError as exc:
        raise _not_found(str(exc)) from exc


@app.get("/recommendations/memory/item-item/{user_id}", response_model=MemoryItemItemResponse)
def memory_item_item(
    user_id: int,
    top_n: int = Query(default=10, ge=1, le=30),
    seeds: int = Query(default=12, ge=1, le=30),
    min_overlap: int = Query(default=3, ge=1, le=40),
) -> dict[str, object]:
    try:
        return service.memory.recommend_item_item(
            user_id,
            top_n=top_n,
            max_seed_movies=seeds,
            min_overlap=min_overlap,
        )
    except KeyError as exc:
        raise _not_found(str(exc)) from exc


@app.post("/model/train", response_model=ModelMetrics)
def train_model(request: ModelTrainRequest) -> dict[str, object]:
    params = request.model_dump() if hasattr(request, "model_dump") else request.dict()
    return service.model.train(**params)


@app.get("/model/status", response_model=ModelStatus)
def model_status() -> dict[str, object]:
    return service.model.status()


@app.get("/model/metrics", response_model=ModelMetrics)
def model_metrics() -> dict[str, object]:
    return service.model.metrics if service.model.metrics else {"trained": False}


@app.get("/recommendations/model/{user_id}", response_model=ModelRecommendationResponse)
def model_recommendations(
    user_id: int,
    top_n: int = Query(default=10, ge=1, le=30),
) -> dict[str, object]:
    try:
        return service.model.recommend(user_id, top_n=top_n)
    except ModelNotTrainedError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except KeyError as exc:
        raise _not_found(str(exc)) from exc


@app.get("/comparison/{user_id}", response_model=ComparisonResponse)
def comparison(
    user_id: int,
    top_n: int = Query(default=8, ge=1, le=20),
) -> dict[str, object]:
    try:
        user_user = service.memory.recommend_user_user(user_id, top_n=top_n)
        item_item = service.memory.recommend_item_item(user_id, top_n=top_n)
    except KeyError as exc:
        raise _not_found(str(exc)) from exc

    model_payload = None
    model_available = service.model.trained
    if model_available:
        try:
            model_payload = service.model.recommend(user_id, top_n=top_n)
        except (ModelNotTrainedError, KeyError):
            model_payload = None
            model_available = False

    return {
        "user_id": int(user_id),
        "memory_user_user": user_user,
        "memory_item_item": item_item,
        "model": model_payload,
        "model_available": model_available,
    }
