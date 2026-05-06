import { Search } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import type { MovieInfo, SimilarMovieResponse } from "@/lib/types";
import { formatNumber, formatScore } from "@/lib/utils";

import { GenreBadges, RecommendationCard } from "./recommendation-card";

type MovieSearchPanelProps = {
  query: string;
  onQueryChange: (value: string) => void;
  movies: MovieInfo[];
  similar: SimilarMovieResponse | null;
  loading: boolean;
  similarLoading: boolean;
  onSelectMovie: (movieId: number) => void;
};

export function MovieSearchPanel({
  query,
  onQueryChange,
  movies,
  similar,
  loading,
  similarLoading,
  onSelectMovie
}: MovieSearchPanelProps) {
  return (
    <div className="grid gap-4 xl:grid-cols-[0.8fr_1.4fr]">
      <Card className="glass-panel border-slate-800/80">
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-xl">
            <Search className="h-5 w-5 text-cyan-300" />
            Buscar pelicula
          </CardTitle>
          <CardDescription>Selecciona una pelicula para calcular similitud item-item directa.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <Input
            value={query}
            onChange={(event) => onQueryChange(event.target.value)}
            placeholder="Ejemplo: Toy Story, Matrix, Batman..."
          />
          {loading ? (
            <div className="space-y-3">
              {Array.from({ length: 6 }).map((_, index) => (
                <Skeleton key={index} className="h-16 bg-slate-800" />
              ))}
            </div>
          ) : movies.length === 0 ? (
            <div className="rounded-lg border border-dashed border-slate-700 p-6 text-sm text-muted-foreground">
              Escribe al menos dos caracteres para buscar peliculas.
            </div>
          ) : (
            <div className="space-y-2">
              {movies.map((movie) => (
                <button
                  key={movie.movie_id}
                  onClick={() => onSelectMovie(movie.movie_id)}
                  className="w-full rounded-xl border border-slate-800 bg-slate-950/45 p-3 text-left transition hover:border-cyan-400/50 hover:bg-cyan-400/10"
                >
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <div className="font-semibold text-slate-100">{movie.title}</div>
                      <div className="mt-2"><GenreBadges genres={movie.genres} limit={2} /></div>
                    </div>
                    <Badge variant="outline" className="shrink-0 border-slate-700">
                      {formatNumber(movie.rating_count)} ratings
                    </Badge>
                  </div>
                  <div className="mt-2 text-xs text-muted-foreground">Promedio: {formatScore(movie.average_rating)}</div>
                </button>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      <RecommendationCard
        title={similar?.movie ? `Similares a ${similar.movie.title}` : "Peliculas similares"}
        description="Similitud calculada con ratings compartidos entre items del dataset real."
        recommendations={similar?.similar_movies ?? []}
        loading={similarLoading}
        scoreLabel="Similitud"
      />
    </div>
  );
}
