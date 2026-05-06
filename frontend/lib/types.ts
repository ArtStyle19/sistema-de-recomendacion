export type HealthResponse = {
  status: string;
  dataset_loaded: boolean;
  model_trained: boolean;
};

export type DatasetSummary = {
  total_ratings: number;
  total_movies: number;
  total_users: number;
  total_tags: number | null;
  total_links: number | null;
  rating_min: number;
  rating_max: number;
  rating_mean: number;
  matrix_density_percent: number;
  genres: string[];
};

export type UserInfo = {
  user_id: number;
  ratings_count: number;
  average_rating: number;
};

export type MovieInfo = {
  movie_id: number;
  title: string;
  genres: string[];
  rating_count: number;
  average_rating: number | null;
};

export type RatingInfo = {
  movie_id: number;
  title: string;
  genres: string[];
  rating: number;
  timestamp: number;
};

export type NeighborInfo = {
  user_id: number;
  similarity: number;
  overlap: number;
  ratings_count: number;
  average_rating: number;
};

export type SeedMovieInfo = {
  movie_id: number;
  title: string;
  genres: string[];
  rating: number;
};

export type RecommendationInfo = {
  movie_id: number;
  title: string;
  genres: string[];
  score: number;
  rating_count: number;
  average_rating: number | null;
  support: number;
  explanation: string;
};

export type SimilarMovieResponse = {
  movie: MovieInfo;
  similar_movies: RecommendationInfo[];
};

export type MemoryUserUserResponse = {
  user_id: number;
  method: string;
  neighbors: NeighborInfo[];
  recommendations: RecommendationInfo[];
};

export type MemoryItemItemResponse = {
  user_id: number;
  method: string;
  seed_movies: SeedMovieInfo[];
  recommendations: RecommendationInfo[];
};

export type ModelMetrics = {
  trained: boolean;
  rmse: number | null;
  mae: number | null;
  epochs: number | null;
  n_factors: number | null;
  learning_rate: number | null;
  regularization: number | null;
  train_size: number | null;
  test_size: number | null;
  training_seconds: number | null;
};

export type ModelStatus = {
  trained: boolean;
  training: boolean;
  metrics: ModelMetrics;
};

export type ModelRecommendationResponse = {
  user_id: number;
  method: string;
  metrics: ModelMetrics;
  recommendations: RecommendationInfo[];
};

export type ComparisonResponse = {
  user_id: number;
  memory_user_user: MemoryUserUserResponse;
  memory_item_item: MemoryItemItemResponse;
  model: ModelRecommendationResponse | null;
  model_available: boolean;
};

export type ModelTrainRequest = {
  n_factors: number;
  n_epochs: number;
  learning_rate: number;
  regularization: number;
  test_size: number;
  random_state: number;
};
