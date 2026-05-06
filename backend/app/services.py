from __future__ import annotations

from .dataset_loader import MovieLensData
from .memory_recommender import MemoryRecommender
from .model_recommender import MatrixFactorizationRecommender


class RecommendationService:
    def __init__(self) -> None:
        self.data = MovieLensData().load()
        self.memory = MemoryRecommender(self.data)
        self.model = MatrixFactorizationRecommender(self.data)


service = RecommendationService()
