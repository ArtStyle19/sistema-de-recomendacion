import { Boxes } from "lucide-react";

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import type { MemoryItemItemResponse } from "@/lib/types";
import { formatScore } from "@/lib/utils";

import { GenreBadges, RecommendationCard } from "./recommendation-card";

type MemoryItemPanelProps = {
  data: MemoryItemItemResponse | null;
  loading: boolean;
};

export function MemoryItemPanel({ data, loading }: MemoryItemPanelProps) {
  return (
    <div className="grid gap-4 xl:grid-cols-[0.8fr_1.4fr]">
      <Card className="glass-panel border-slate-800/80">
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-xl">
            <Boxes className="h-5 w-5 text-amber-300" />
            Peliculas semilla
          </CardTitle>
          <CardDescription>Peliculas que el usuario califico alto y que activan el metodo item-item.</CardDescription>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="space-y-3">
              {Array.from({ length: 8 }).map((_, index) => (
                <Skeleton key={index} className="h-14 bg-slate-800" />
              ))}
            </div>
          ) : !data || data.seed_movies.length === 0 ? (
            <div className="rounded-lg border border-dashed border-slate-700 p-6 text-sm text-muted-foreground">
              No hay peliculas semilla suficientes para este usuario.
            </div>
          ) : (
            <div className="space-y-2">
              {data.seed_movies.slice(0, 10).map((movie) => (
                <div key={movie.movie_id} className="rounded-xl border border-slate-800 bg-slate-950/45 p-3">
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <div className="font-semibold text-slate-100">{movie.title}</div>
                      <div className="mt-2"><GenreBadges genres={movie.genres} limit={2} /></div>
                    </div>
                    <div className="rounded-full bg-amber-300 px-2.5 py-1 text-xs font-bold text-slate-950">
                      {formatScore(movie.rating)}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      <RecommendationCard
        title="Recomendaciones item-item"
        description="Peliculas similares a las favoritas del usuario, ponderadas por su rating real."
        recommendations={data?.recommendations ?? []}
        loading={loading}
        scoreLabel="Score"
      />
    </div>
  );
}
