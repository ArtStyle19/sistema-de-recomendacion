from __future__ import annotations

import time
from typing import Any

import numpy as np

from . import config
from .dataset_loader import MovieLensData


class ModelNotTrainedError(RuntimeError):
    """Raised when recommendations are requested before training the model."""


class MatrixFactorizationRecommender:
    def __init__(self, data: MovieLensData) -> None:
        self.data = data
        self.trained = False
        self.training = False
        self.metrics: dict[str, Any] = {"trained": False}

        self.user_to_index: dict[int, int] = {}
        self.index_to_user: np.ndarray | None = None
        self.movie_to_index: dict[int, int] = {}
        self.index_to_movie: np.ndarray | None = None

        self.global_mean = 0.0
        self.user_bias: np.ndarray | None = None
        self.movie_bias: np.ndarray | None = None
        self.user_factors: np.ndarray | None = None
        self.movie_factors: np.ndarray | None = None

    @staticmethod
    def _clip(values: np.ndarray | float) -> np.ndarray | float:
        return np.clip(values, config.MIN_RATING, config.MAX_RATING)

    def train(
        self,
        n_factors: int = 32,
        n_epochs: int = 15,
        learning_rate: float = 0.01,
        regularization: float = 0.05,
        test_size: float = 0.2,
        random_state: int = 42,
    ) -> dict[str, Any]:
        if self.data.ratings is None:
            raise RuntimeError("El dataset debe estar cargado antes de entrenar el modelo.")

        self.training = True
        start = time.perf_counter()
        try:
            ratings = self.data.ratings
            user_ids = np.array(sorted(ratings["userId"].unique()), dtype=np.int32)
            movie_ids = np.array(sorted(ratings["movieId"].unique()), dtype=np.int32)
            self.user_to_index = {int(user_id): idx for idx, user_id in enumerate(user_ids)}
            self.movie_to_index = {int(movie_id): idx for idx, movie_id in enumerate(movie_ids)}
            self.index_to_user = user_ids
            self.index_to_movie = movie_ids

            user_indices = ratings["userId"].map(self.user_to_index).to_numpy(dtype=np.int32)
            movie_indices = ratings["movieId"].map(self.movie_to_index).to_numpy(dtype=np.int32)
            rating_values = ratings["rating"].to_numpy(dtype=np.float64)

            rng = np.random.default_rng(random_state)
            indices = np.arange(len(rating_values), dtype=np.int32)
            rng.shuffle(indices)
            test_count = max(1, int(len(indices) * test_size))
            test_indices = indices[:test_count]
            train_indices = indices[test_count:]

            train_users = user_indices[train_indices]
            train_movies = movie_indices[train_indices]
            train_ratings = rating_values[train_indices]
            test_users = user_indices[test_indices]
            test_movies = movie_indices[test_indices]
            test_ratings = rating_values[test_indices]

            n_users = len(user_ids)
            n_movies = len(movie_ids)
            self.global_mean = float(train_ratings.mean())
            self.user_bias = np.zeros(n_users, dtype=np.float64)
            self.movie_bias = np.zeros(n_movies, dtype=np.float64)
            self.user_factors = rng.normal(0, 0.08, size=(n_users, n_factors)).astype(np.float64)
            self.movie_factors = rng.normal(0, 0.08, size=(n_movies, n_factors)).astype(np.float64)

            train_order = np.arange(len(train_ratings), dtype=np.int32)
            for _epoch in range(n_epochs):
                rng.shuffle(train_order)
                for pos in train_order:
                    user_idx = train_users[pos]
                    movie_idx = train_movies[pos]
                    rating = train_ratings[pos]

                    user_vector = self.user_factors[user_idx].copy()
                    movie_vector = self.movie_factors[movie_idx].copy()
                    prediction = (
                        self.global_mean
                        + self.user_bias[user_idx]
                        + self.movie_bias[movie_idx]
                        + float(np.dot(user_vector, movie_vector))
                    )
                    error = rating - prediction

                    self.user_bias[user_idx] += learning_rate * (
                        error - regularization * self.user_bias[user_idx]
                    )
                    self.movie_bias[movie_idx] += learning_rate * (
                        error - regularization * self.movie_bias[movie_idx]
                    )
                    self.user_factors[user_idx] += learning_rate * (
                        error * movie_vector - regularization * user_vector
                    )
                    self.movie_factors[movie_idx] += learning_rate * (
                        error * user_vector - regularization * movie_vector
                    )

            self.trained = True
            predictions = self._predict_indices(test_users, test_movies)
            errors = test_ratings - predictions
            rmse = float(np.sqrt(np.mean(errors**2)))
            mae = float(np.mean(np.abs(errors)))
            elapsed = time.perf_counter() - start

            self.metrics = {
                "trained": True,
                "rmse": round(rmse, 6),
                "mae": round(mae, 6),
                "epochs": int(n_epochs),
                "n_factors": int(n_factors),
                "learning_rate": float(learning_rate),
                "regularization": float(regularization),
                "train_size": int(len(train_indices)),
                "test_size": int(len(test_indices)),
                "training_seconds": round(float(elapsed), 4),
            }
            return self.metrics
        finally:
            self.training = False

    def _require_trained(self) -> None:
        if not self.trained:
            raise ModelNotTrainedError("El modelo aun no esta entrenado. Ejecuta POST /model/train.")
        if (
            self.user_bias is None
            or self.movie_bias is None
            or self.user_factors is None
            or self.movie_factors is None
        ):
            raise ModelNotTrainedError("El modelo no tiene parametros entrenados disponibles.")

    def _predict_indices(self, user_indices: np.ndarray, movie_indices: np.ndarray) -> np.ndarray:
        self._require_trained()
        assert self.user_bias is not None
        assert self.movie_bias is not None
        assert self.user_factors is not None
        assert self.movie_factors is not None
        predictions = (
            self.global_mean
            + self.user_bias[user_indices]
            + self.movie_bias[movie_indices]
            + np.sum(self.user_factors[user_indices] * self.movie_factors[movie_indices], axis=1)
        )
        return self._clip(predictions)  # type: ignore[return-value]

    def predict(self, user_id: int, movie_id: int) -> float:
        self._require_trained()
        if user_id not in self.user_to_index:
            raise KeyError(f"No existe el usuario {user_id} en el modelo.")
        if movie_id not in self.movie_to_index:
            raise KeyError(f"No existe la pelicula {movie_id} en el modelo.")
        prediction = self._predict_indices(
            np.array([self.user_to_index[user_id]], dtype=np.int32),
            np.array([self.movie_to_index[movie_id]], dtype=np.int32),
        )[0]
        return round(float(prediction), 4)

    def recommend(self, user_id: int, top_n: int = 10) -> dict[str, Any]:
        self._require_trained()
        user_id = int(user_id)
        if user_id not in self.user_to_index:
            raise KeyError(f"No existe el usuario {user_id} en el modelo.")
        assert self.index_to_movie is not None

        seen_movies = set(self.data.user_ratings.get(user_id, {}))
        candidate_movie_ids = [int(movie_id) for movie_id in self.index_to_movie if int(movie_id) not in seen_movies]
        candidate_indices = np.array([self.movie_to_index[movie_id] for movie_id in candidate_movie_ids], dtype=np.int32)
        user_indices = np.full(len(candidate_indices), self.user_to_index[user_id], dtype=np.int32)
        predictions = self._predict_indices(user_indices, candidate_indices)

        if len(predictions) == 0:
            return {
                "user_id": user_id,
                "method": "model_matrix_factorization",
                "metrics": self.metrics,
                "recommendations": [],
            }

        top_positions = np.argsort(predictions)[::-1][:top_n]
        recommendations = []
        for position in top_positions:
            movie_id = candidate_movie_ids[int(position)]
            movie = self.data.get_movie(movie_id)
            if movie is None:
                continue
            recommendations.append(
                {
                    "movie_id": movie["movie_id"],
                    "title": movie["title"],
                    "genres": movie["genres"],
                    "score": round(float(predictions[position]), 4),
                    "rating_count": movie["rating_count"],
                    "average_rating": movie["average_rating"],
                    "support": int(movie["rating_count"]),
                    "explanation": "Prediccion aprendida con factorizacion matricial y factores latentes.",
                }
            )

        return {
            "user_id": user_id,
            "method": "model_matrix_factorization",
            "metrics": self.metrics,
            "recommendations": recommendations,
        }

    def status(self) -> dict[str, Any]:
        return {
            "trained": bool(self.trained),
            "training": bool(self.training),
            "metrics": self.metrics if self.metrics else {"trained": False},
        }
