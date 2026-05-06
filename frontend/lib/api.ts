import type {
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
  UserInfo
} from "@/lib/types";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {})
    },
    cache: "no-store"
  });

  if (!response.ok) {
    let detail = `HTTP ${response.status}`;
    try {
      const payload = (await response.json()) as { detail?: string };
      if (payload.detail) detail = payload.detail;
    } catch {
      detail = response.statusText || detail;
    }
    throw new Error(detail);
  }

  return response.json() as Promise<T>;
}

export const api = {
  url: API_URL,
  health: () => request<HealthResponse>("/health"),
  summary: () => request<DatasetSummary>("/dataset/summary"),
  users: () => request<UserInfo[]>("/users"),
  userRatings: (userId: number, limit = 20) => request<RatingInfo[]>(`/users/${userId}/ratings?limit=${limit}`),
  searchMovies: (query: string, limit = 12) =>
    request<MovieInfo[]>(`/movies/search?q=${encodeURIComponent(query)}&limit=${limit}`),
  similarMovies: (movieId: number, topN = 10) =>
    request<SimilarMovieResponse>(`/movies/${movieId}/similar?top_n=${topN}`),
  memoryUserUser: (userId: number, topN = 10) =>
    request<MemoryUserUserResponse>(`/recommendations/memory/user-user/${userId}?top_n=${topN}`),
  memoryItemItem: (userId: number, topN = 10) =>
    request<MemoryItemItemResponse>(`/recommendations/memory/item-item/${userId}?top_n=${topN}`),
  trainModel: (payload: ModelTrainRequest) =>
    request<ModelMetrics>("/model/train", {
      method: "POST",
      body: JSON.stringify(payload)
    }),
  modelStatus: () => request<ModelStatus>("/model/status"),
  modelRecommendations: (userId: number, topN = 10) =>
    request<ModelRecommendationResponse>(`/recommendations/model/${userId}?top_n=${topN}`),
  comparison: (userId: number, topN = 8) => request<ComparisonResponse>(`/comparison/${userId}?top_n=${topN}`)
};
