from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any

import pandas as pd

from . import config


class DatasetError(RuntimeError):
    """Raised when the real MovieLens dataset cannot be loaded."""


class MovieLensData:
    def __init__(self, dataset_dir: Path = config.DATASET_DIR) -> None:
        self.dataset_dir = dataset_dir
        self.ratings: pd.DataFrame | None = None
        self.movies: pd.DataFrame | None = None
        self.tags: pd.DataFrame | None = None
        self.links: pd.DataFrame | None = None

        self.movie_lookup: dict[int, dict[str, Any]] = {}
        self.user_ratings: dict[int, dict[int, float]] = {}
        self.user_timestamps: dict[int, dict[int, int]] = {}
        self.movie_ratings: dict[int, dict[int, float]] = {}
        self.user_average: dict[int, float] = {}
        self.movie_average: dict[int, float] = {}
        self.user_rating_count: dict[int, int] = {}
        self.movie_rating_count: dict[int, int] = {}
        self.genres: list[str] = []

    def load(self) -> "MovieLensData":
        self._validate_files()

        ratings = pd.read_csv(config.RATINGS_FILE)
        movies = pd.read_csv(config.MOVIES_FILE)

        self._validate_columns(
            ratings,
            {"userId", "movieId", "rating", "timestamp"},
            config.RATINGS_FILE,
        )
        self._validate_columns(movies, {"movieId", "title", "genres"}, config.MOVIES_FILE)

        ratings = ratings[["userId", "movieId", "rating", "timestamp"]].dropna()
        ratings["userId"] = ratings["userId"].astype(int)
        ratings["movieId"] = ratings["movieId"].astype(int)
        ratings["rating"] = ratings["rating"].astype(float)
        ratings["timestamp"] = ratings["timestamp"].astype(int)

        movies = movies[["movieId", "title", "genres"]].dropna(subset=["movieId", "title"])
        movies["movieId"] = movies["movieId"].astype(int)
        movies["title"] = movies["title"].astype(str)
        movies["genres"] = movies["genres"].fillna("(no genres listed)").astype(str)
        movies["genres_list"] = movies["genres"].map(self._split_genres)

        self.ratings = ratings
        self.movies = movies
        self.tags = self._load_optional_csv(config.TAGS_FILE)
        self.links = self._load_optional_csv(config.LINKS_FILE)

        self._build_indexes()
        return self

    def _validate_files(self) -> None:
        missing = [path for path in (config.RATINGS_FILE, config.MOVIES_FILE) if not path.exists()]
        if missing:
            missing_names = ", ".join(str(path) for path in missing)
            raise DatasetError(
                f"No se encontro el dataset real requerido. Archivos faltantes: {missing_names}"
            )

    @staticmethod
    def _validate_columns(df: pd.DataFrame, required: set[str], path: Path) -> None:
        missing = required.difference(df.columns)
        if missing:
            columns = ", ".join(sorted(missing))
            raise DatasetError(f"El archivo {path} no contiene las columnas requeridas: {columns}")

    @staticmethod
    def _load_optional_csv(path: Path) -> pd.DataFrame | None:
        if not path.exists():
            return None
        return pd.read_csv(path)

    @staticmethod
    def _split_genres(value: str) -> list[str]:
        if not value or value == "(no genres listed)":
            return []
        return [genre.strip() for genre in value.split("|") if genre.strip()]

    def _build_indexes(self) -> None:
        if self.ratings is None or self.movies is None:
            raise DatasetError("El dataset debe cargarse antes de construir indices.")

        self.movie_lookup = {}
        for row in self.movies.itertuples(index=False):
            movie_id = int(row.movieId)
            self.movie_lookup[movie_id] = {
                "movie_id": movie_id,
                "title": str(row.title),
                "genres": list(row.genres_list),
            }

        self.user_ratings = {}
        self.user_timestamps = {}
        for user_id, group in self.ratings.groupby("userId", sort=False):
            ratings_map: dict[int, float] = {}
            timestamps_map: dict[int, int] = {}
            for row in group.itertuples(index=False):
                movie_id = int(row.movieId)
                ratings_map[movie_id] = float(row.rating)
                timestamps_map[movie_id] = int(row.timestamp)
            self.user_ratings[int(user_id)] = ratings_map
            self.user_timestamps[int(user_id)] = timestamps_map

        self.movie_ratings = {}
        for movie_id, group in self.ratings.groupby("movieId", sort=False):
            self.movie_ratings[int(movie_id)] = {
                int(row.userId): float(row.rating) for row in group.itertuples(index=False)
            }

        self.user_average = {
            user_id: float(sum(ratings.values()) / len(ratings))
            for user_id, ratings in self.user_ratings.items()
            if ratings
        }
        self.movie_average = {
            movie_id: float(sum(ratings.values()) / len(ratings))
            for movie_id, ratings in self.movie_ratings.items()
            if ratings
        }
        self.user_rating_count = {user_id: len(ratings) for user_id, ratings in self.user_ratings.items()}
        self.movie_rating_count = {
            movie_id: len(ratings) for movie_id, ratings in self.movie_ratings.items()
        }

        genre_counter: Counter[str] = Counter()
        for movie in self.movie_lookup.values():
            genre_counter.update(movie["genres"])
        self.genres = sorted(genre_counter)

    def summary(self) -> dict[str, Any]:
        if self.ratings is None or self.movies is None:
            raise DatasetError("El dataset no esta cargado.")

        total_users = len(self.user_ratings)
        total_movies = len(self.movies)
        total_cells = total_users * total_movies
        density = (len(self.ratings) / total_cells) * 100 if total_cells else 0.0

        return {
            "total_ratings": int(len(self.ratings)),
            "total_movies": int(total_movies),
            "total_users": int(total_users),
            "total_tags": int(len(self.tags)) if self.tags is not None else None,
            "total_links": int(len(self.links)) if self.links is not None else None,
            "rating_min": float(self.ratings["rating"].min()),
            "rating_max": float(self.ratings["rating"].max()),
            "rating_mean": float(self.ratings["rating"].mean()),
            "matrix_density_percent": float(density),
            "genres": self.genres,
        }

    def users(self) -> list[dict[str, Any]]:
        rows = []
        for user_id in sorted(self.user_ratings):
            rows.append(
                {
                    "user_id": int(user_id),
                    "ratings_count": int(self.user_rating_count[user_id]),
                    "average_rating": round(float(self.user_average[user_id]), 4),
                }
            )
        return rows

    def get_movie(self, movie_id: int) -> dict[str, Any] | None:
        movie = self.movie_lookup.get(int(movie_id))
        if movie is None:
            return None
        rating_count = self.movie_rating_count.get(int(movie_id), 0)
        average_rating = self.movie_average.get(int(movie_id))
        return {
            "movie_id": int(movie["movie_id"]),
            "title": str(movie["title"]),
            "genres": list(movie["genres"]),
            "rating_count": int(rating_count),
            "average_rating": round(float(average_rating), 4) if average_rating is not None else None,
        }

    def get_user_ratings(self, user_id: int, limit: int = 25) -> list[dict[str, Any]]:
        ratings = self.user_ratings.get(int(user_id))
        if ratings is None:
            raise KeyError(f"No existe el usuario {user_id} en el dataset.")

        timestamps = self.user_timestamps.get(int(user_id), {})
        sorted_items = sorted(
            ratings.items(),
            key=lambda item: (item[1], timestamps.get(item[0], 0)),
            reverse=True,
        )[:limit]

        result = []
        for movie_id, rating in sorted_items:
            movie = self.get_movie(movie_id)
            if movie is None:
                continue
            result.append(
                {
                    "movie_id": movie["movie_id"],
                    "title": movie["title"],
                    "genres": movie["genres"],
                    "rating": round(float(rating), 2),
                    "timestamp": int(timestamps.get(movie_id, 0)),
                }
            )
        return result

    def search_movies(self, query: str, limit: int = 12) -> list[dict[str, Any]]:
        if self.movies is None:
            raise DatasetError("El dataset no esta cargado.")
        q = query.strip().lower()
        if not q:
            candidates = sorted(
                self.movie_lookup,
                key=lambda movie_id: (
                    self.movie_rating_count.get(movie_id, 0),
                    self.movie_average.get(movie_id, 0.0),
                ),
                reverse=True,
            )[:limit]
            return [movie for movie_id in candidates if (movie := self.get_movie(movie_id)) is not None]

        matches = self.movies[self.movies["title"].str.lower().str.contains(q, regex=False)]
        movie_ids = [int(movie_id) for movie_id in matches["movieId"].tolist()]
        movie_ids.sort(
            key=lambda movie_id: (
                self.movie_rating_count.get(movie_id, 0),
                self.movie_average.get(movie_id, 0.0),
            ),
            reverse=True,
        )
        return [movie for movie_id in movie_ids[:limit] if (movie := self.get_movie(movie_id)) is not None]
