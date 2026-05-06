import { Network } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import type { MemoryUserUserResponse } from "@/lib/types";
import { formatScore } from "@/lib/utils";

import { RecommendationCard } from "./recommendation-card";

type MemoryUserPanelProps = {
  data: MemoryUserUserResponse | null;
  loading: boolean;
};

export function MemoryUserPanel({ data, loading }: MemoryUserPanelProps) {
  return (
    <div className="grid gap-4 xl:grid-cols-[0.8fr_1.4fr]">
      <Card className="glass-panel border-slate-800/80">
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-xl">
            <Network className="h-5 w-5 text-cyan-300" />
            Vecinos similares
          </CardTitle>
          <CardDescription>Usuarios con patrones de rating similares al usuario objetivo.</CardDescription>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="space-y-3">
              {Array.from({ length: 8 }).map((_, index) => (
                <Skeleton key={index} className="h-12 bg-slate-800" />
              ))}
            </div>
          ) : !data || data.neighbors.length === 0 ? (
            <div className="rounded-lg border border-dashed border-slate-700 p-6 text-sm text-muted-foreground">
              No se encontraron vecinos suficientes.
            </div>
          ) : (
            <div className="space-y-2">
              {data.neighbors.slice(0, 10).map((neighbor) => (
                <div key={neighbor.user_id} className="rounded-xl border border-slate-800 bg-slate-950/45 p-3">
                  <div className="flex items-center justify-between gap-3">
                    <div className="font-semibold text-slate-100">Usuario {neighbor.user_id}</div>
                    <Badge className="bg-cyan-400 text-slate-950">{formatScore(neighbor.similarity)}</Badge>
                  </div>
                  <div className="mt-2 text-xs text-muted-foreground">
                    Overlap: {neighbor.overlap} peliculas | Ratings: {neighbor.ratings_count} | Promedio: {formatScore(neighbor.average_rating)}
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      <RecommendationCard
        title="Recomendaciones usuario-usuario"
        description="Predicciones calculadas por vecinos cercanos en la matriz usuario-pelicula."
        recommendations={data?.recommendations ?? []}
        loading={loading}
        scoreLabel="Rating estimado"
      />
    </div>
  );
}
