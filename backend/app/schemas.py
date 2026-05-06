from __future__ import annotations

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    dataset_loaded: bool
    model_trained: bool


class DatasetSummary(BaseModel):
    total_ratings: int
    total_movies: int
    total_users: int
    total_tags: int | None = None
    total_links: int | None = None
    rating_min: float
    rating_max: float
    rating_mean: float
    matrix_density_percent: float
    genres: list[str]


class UserInfo(BaseModel):
    user_id: int
    ratings_count: int
    average_rating: float


class MovieInfo(BaseModel):
    movie_id: int
    title: str
    genres: list[str]
    rating_count: int = 0
    average_rating: float | None = None


class RatingInfo(BaseModel):
    movie_id: int
    title: str
    genres: list[str]
    rating: float
    timestamp: int


class NeighborInfo(BaseModel):
    user_id: int
    similarity: float
    overlap: int
    ratings_count: int
    average_rating: float


class SeedMovieInfo(BaseModel):
    movie_id: int
    title: str
    genres: list[str]
    rating: float


class RecommendationInfo(BaseModel):
    movie_id: int
    title: str
    genres: list[str]
    score: float
    rating_count: int = 0
    average_rating: float | None = None
    support: int = 0
    explanation: str


class SimilarMovieResponse(BaseModel):
    movie: MovieInfo
    similar_movies: list[RecommendationInfo]


class MemoryUserUserResponse(BaseModel):
    user_id: int
    method: str
    neighbors: list[NeighborInfo]
    recommendations: list[RecommendationInfo]


class MemoryItemItemResponse(BaseModel):
    user_id: int
    method: str
    seed_movies: list[SeedMovieInfo]
    recommendations: list[RecommendationInfo]


class ModelTrainRequest(BaseModel):
    n_factors: int = Field(default=32, ge=4, le=128)
    n_epochs: int = Field(default=15, ge=1, le=60)
    learning_rate: float = Field(default=0.01, gt=0, le=0.1)
    regularization: float = Field(default=0.05, ge=0, le=1)
    test_size: float = Field(default=0.2, gt=0.05, lt=0.5)
    random_state: int = 42


class ModelMetrics(BaseModel):
    trained: bool
    rmse: float | None = None
    mae: float | None = None
    epochs: int | None = None
    n_factors: int | None = None
    learning_rate: float | None = None
    regularization: float | None = None
    train_size: int | None = None
    test_size: int | None = None
    training_seconds: float | None = None


class ModelStatus(BaseModel):
    trained: bool
    training: bool
    metrics: ModelMetrics


class ModelRecommendationResponse(BaseModel):
    user_id: int
    method: str
    metrics: ModelMetrics
    recommendations: list[RecommendationInfo]


class ComparisonResponse(BaseModel):
    user_id: int
    memory_user_user: MemoryUserUserResponse
    memory_item_item: MemoryItemItemResponse
    model: ModelRecommendationResponse | None
    model_available: bool
