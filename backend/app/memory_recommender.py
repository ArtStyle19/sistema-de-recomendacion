from __future__ import annotations

from collections import Counter, defaultdict
from math import sqrt
from typing import Any

from . import config
from .dataset_loader import MovieLensData


class MemoryRecommender:
    def __init__(self, data: MovieLensData) -> None:
        self.data = data
        self._item_similarity_cache: dict[tuple[int, int], tuple[float | None, int]] = {}

    @staticmethod
    def _clip_rating(value: float) -> float:
        return max(config.MIN_RATING, min(config.MAX_RATING, value))

    @staticmethod
    def _cosine(values_a: list[float], values_b: list[float]) -> float | None:
        numerator = sum(a * b for a, b in zip(values_a, values_b))
        norm_a = sqrt(sum(a * a for a in values_a))
        norm_b = sqrt(sum(b * b for b in values_b))
        denominator = norm_a * norm_b
        if denominator <= 1e-12:
            return None
        return numerator / denominator

    def _recommendation_payload(
        self,
        movie_id: int,
        score: float,
        support: int,
        explanation: str,
    ) -> dict[str, Any] | None:
        movie = self.data.get_movie(movie_id)
        if movie is None:
            return None
        return {
            "movie_id": movie["movie_id"],
            "title": movie["title"],
            "genres": movie["genres"],
            "score": round(float(self._clip_rating(score)), 4),
            "rating_count": movie["rating_count"],
            "average_rating": movie["average_rating"],
            "support": int(support),
            "explanation": explanation,
        }

    def _user_similarity(
        self,
        user_a: int,
        user_b: int,
        min_overlap: int,
    ) -> tuple[float | None, int]:
        ratings_a = self.data.user_ratings[user_a]
        ratings_b = self.data.user_ratings[user_b]
        common = set(ratings_a).intersection(ratings_b)
        overlap = len(common)
        if overlap < min_overlap:
            return None, overlap

        avg_a = self.data.user_average[user_a]
        avg_b = self.data.user_average[user_b]
        centered_a = [ratings_a[movie_id] - avg_a for movie_id in common]
        centered_b = [ratings_b[movie_id] - avg_b for movie_id in common]
        similarity = self._cosine(centered_a, centered_b)

        if similarity is None:
            raw_a = [ratings_a[movie_id] for movie_id in common]
            raw_b = [ratings_b[movie_id] for movie_id in common]
            similarity = self._cosine(raw_a, raw_b)
        return similarity, overlap

    def recommend_user_user(
        self,
        user_id: int,
        top_n: int = 10,
        neighbor_limit: int = 24,
        min_overlap: int = 3,
    ) -> dict[str, Any]:
        user_id = int(user_id)
        if user_id not in self.data.user_ratings:
            raise KeyError(f"No existe el usuario {user_id} en el dataset.")

        target_ratings = self.data.user_ratings[user_id]
        target_avg = self.data.user_average[user_id]

        candidate_users: set[int] = set()
        for movie_id in target_ratings:
            candidate_users.update(self.data.movie_ratings.get(movie_id, {}).keys())
        candidate_users.discard(user_id)

        neighbors: list[dict[str, Any]] = []
        for candidate_user_id in candidate_users:
            similarity, overlap = self._user_similarity(user_id, candidate_user_id, min_overlap)
            if similarity is None or similarity <= 0:
                continue
            neighbors.append(
                {
                    "user_id": int(candidate_user_id),
                    "similarity": round(float(similarity), 6),
                    "overlap": int(overlap),
                    "ratings_count": int(self.data.user_rating_count[candidate_user_id]),
                    "average_rating": round(float(self.data.user_average[candidate_user_id]), 4),
                }
            )

        neighbors.sort(key=lambda item: (item["similarity"], item["overlap"]), reverse=True)
        selected_neighbors = neighbors[:neighbor_limit]

        score_numerator: defaultdict[int, float] = defaultdict(float)
        score_denominator: defaultdict[int, float] = defaultdict(float)
        support: Counter[int] = Counter()

        for neighbor in selected_neighbors:
            neighbor_id = int(neighbor["user_id"])
            similarity = float(neighbor["similarity"])
            neighbor_avg = self.data.user_average[neighbor_id]
            for movie_id, rating in self.data.user_ratings[neighbor_id].items():
                if movie_id in target_ratings:
                    continue
                score_numerator[movie_id] += similarity * (rating - neighbor_avg)
                score_denominator[movie_id] += abs(similarity)
                support[movie_id] += 1

        recommendations: list[dict[str, Any]] = []
        for movie_id, numerator in score_numerator.items():
            denominator = score_denominator[movie_id]
            if denominator <= 1e-12:
                continue
            predicted = target_avg + numerator / denominator
            payload = self._recommendation_payload(
                movie_id,
                predicted,
                support[movie_id],
                "Prediccion ponderada por usuarios con gustos similares.",
            )
            if payload is not None:
                recommendations.append(payload)

        recommendations.sort(
            key=lambda item: (item["score"], item["support"], item["average_rating"] or 0),
            reverse=True,
        )

        return {
            "user_id": user_id,
            "method": "memory_user_user",
            "neighbors": selected_neighbors,
            "recommendations": recommendations[:top_n],
        }

    def _item_similarity(
        self,
        movie_a: int,
        movie_b: int,
        min_overlap: int = 3,
    ) -> tuple[float | None, int]:
        if movie_a == movie_b:
            return 1.0, self.data.movie_rating_count.get(movie_a, 0)
        key = tuple(sorted((int(movie_a), int(movie_b))))
        cached = self._item_similarity_cache.get(key)
        if cached is not None:
            return cached

        ratings_a = self.data.movie_ratings.get(int(movie_a), {})
        ratings_b = self.data.movie_ratings.get(int(movie_b), {})
        common_users = set(ratings_a).intersection(ratings_b)
        overlap = len(common_users)
        if overlap < min_overlap:
            result = (None, overlap)
            self._item_similarity_cache[key] = result
            return result

        # Adjusted cosine: subtract each user's mean rating before comparing items.
        centered_a = [ratings_a[user] - self.data.user_average[user] for user in common_users]
        centered_b = [ratings_b[user] - self.data.user_average[user] for user in common_users]
        similarity = self._cosine(centered_a, centered_b)

        if similarity is None:
            raw_a = [ratings_a[user] for user in common_users]
            raw_b = [ratings_b[user] for user in common_users]
            similarity = self._cosine(raw_a, raw_b)

        result = (similarity, overlap)
        self._item_similarity_cache[key] = result
        return result

    def similar_movies(
        self,
        movie_id: int,
        top_n: int = 10,
        min_overlap: int = 3,
        candidate_limit: int = 1400,
    ) -> dict[str, Any]:
        movie_id = int(movie_id)
        movie = self.data.get_movie(movie_id)
        if movie is None:
            raise KeyError(f"No existe la pelicula {movie_id} en el dataset.")

        candidate_counter: Counter[int] = Counter()
        for user_id in self.data.movie_ratings.get(movie_id, {}):
            for candidate_id in self.data.user_ratings.get(user_id, {}):
                if candidate_id != movie_id:
                    candidate_counter[candidate_id] += 1

        scored: list[dict[str, Any]] = []
        for candidate_id, co_count in candidate_counter.most_common(candidate_limit):
            similarity, overlap = self._item_similarity(movie_id, candidate_id, min_overlap)
            if similarity is None or similarity <= 0:
                continue
            payload = self._recommendation_payload(
                candidate_id,
                similarity * config.MAX_RATING,
                overlap,
                "Similitud item-item calculada por ratings compartidos.",
            )
            if payload is not None:
                payload["score"] = round(float(similarity), 6)
                payload["support"] = int(max(overlap, co_count))
                scored.append(payload)

        scored.sort(
            key=lambda item: (item["score"], item["support"], item["average_rating"] or 0),
            reverse=True,
        )
        return {"movie": movie, "similar_movies": scored[:top_n]}

    def recommend_item_item(
        self,
        user_id: int,
        top_n: int = 10,
        max_seed_movies: int = 12,
        min_overlap: int = 3,
        candidate_limit: int = 1100,
    ) -> dict[str, Any]:
        user_id = int(user_id)
        if user_id not in self.data.user_ratings:
            raise KeyError(f"No existe el usuario {user_id} en el dataset.")

        target_ratings = self.data.user_ratings[user_id]
        seen_movies = set(target_ratings)
        positive_movies = [(movie_id, rating) for movie_id, rating in target_ratings.items() if rating >= 4.0]
        if not positive_movies:
            positive_movies = sorted(target_ratings.items(), key=lambda item: item[1], reverse=True)[:max_seed_movies]
        positive_movies.sort(
            key=lambda item: (item[1], self.data.movie_rating_count.get(item[0], 0)),
            reverse=True,
        )
        seed_movies = positive_movies[:max_seed_movies]

        candidate_counter: Counter[int] = Counter()
        for seed_movie_id, _rating in seed_movies:
            for user in self.data.movie_ratings.get(seed_movie_id, {}):
                for candidate_id, candidate_rating in self.data.user_ratings.get(user, {}).items():
                    if candidate_id in seen_movies:
                        continue
                    if candidate_rating >= 3.5:
                        candidate_counter[candidate_id] += 1

        recommendations: list[dict[str, Any]] = []
        for candidate_id, _co_count in candidate_counter.most_common(candidate_limit):
            numerator = 0.0
            denominator = 0.0
            support = 0
            for seed_movie_id, seed_rating in seed_movies:
                similarity, _overlap = self._item_similarity(seed_movie_id, candidate_id, min_overlap)
                if similarity is None or similarity <= 0:
                    continue
                numerator += similarity * seed_rating
                denominator += abs(similarity)
                support += 1

            if denominator <= 1e-12 or support == 0:
                continue
            score = numerator / denominator
            payload = self._recommendation_payload(
                candidate_id,
                score,
                support,
                "Score ponderado por peliculas similares que el usuario califico alto.",
            )
            if payload is not None:
                recommendations.append(payload)

        recommendations.sort(
            key=lambda item: (item["score"], item["support"], item["average_rating"] or 0),
            reverse=True,
        )

        seed_payload = []
        for movie_id, rating in seed_movies:
            movie = self.data.get_movie(movie_id)
            if movie is None:
                continue
            seed_payload.append(
                {
                    "movie_id": movie["movie_id"],
                    "title": movie["title"],
                    "genres": movie["genres"],
                    "rating": round(float(rating), 2),
                }
            )

        return {
            "user_id": user_id,
            "method": "memory_item_item",
            "seed_movies": seed_payload,
            "recommendations": recommendations[:top_n],
        }
