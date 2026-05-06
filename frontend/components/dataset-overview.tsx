import { Activity, Database, Film, Tags, Users } from "lucide-react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import type { DatasetSummary, HealthResponse } from "@/lib/types";
import { formatNumber, formatScore } from "@/lib/utils";

type DatasetOverviewProps = {
  summary: DatasetSummary | null;
  health: HealthResponse | null;
  loading: boolean;
};

const metricClass = "metric-glow rounded-2xl border border-slate-800 bg-slate-950/45 p-4";

export function DatasetOverview({ summary, health, loading }: DatasetOverviewProps) {
  if (loading) {
    return (
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-5">
        {Array.from({ length: 5 }).map((_, index) => (
          <Skeleton key={index} className="h-32 rounded-2xl bg-slate-800" />
        ))}
      </div>
    );
  }

  if (!summary) return null;

  const metrics = [
    { label: "Ratings", value: formatNumber(summary.total_ratings), icon: Database, accent: "text-cyan-300" },
    { label: "Peliculas", value: formatNumber(summary.total_movies), icon: Film, accent: "text-amber-300" },
    { label: "Usuarios", value: formatNumber(summary.total_users), icon: Users, accent: "text-emerald-300" },
    { label: "Tags", value: formatNumber(summary.total_tags ?? 0), icon: Tags, accent: "text-fuchsia-300" },
    { label: "Densidad", value: `${formatScore(summary.matrix_density_percent)}%`, icon: Activity, accent: "text-sky-300" }
  ];

  return (
    <Card className="glass-panel border-slate-800/80">
      <CardHeader className="pb-4">
        <div className="flex flex-col gap-2 md:flex-row md:items-center md:justify-between">
          <CardTitle className="text-xl">Dataset MovieLens real</CardTitle>
          <div className="rounded-full border border-emerald-400/30 bg-emerald-400/10 px-3 py-1 text-xs font-semibold text-emerald-200">
            API {health?.status === "ok" ? "conectada" : "sin conexion"}
          </div>
        </div>
      </CardHeader>
      <CardContent>
        <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-5">
          {metrics.map((metric) => {
            const Icon = metric.icon;
            return (
              <div key={metric.label} className={metricClass}>
                <div className="flex items-center justify-between gap-3">
                  <span className="text-sm text-muted-foreground">{metric.label}</span>
                  <Icon className={`h-5 w-5 ${metric.accent}`} />
                </div>
                <div className="mt-3 text-2xl font-bold tracking-tight text-slate-50">{metric.value}</div>
              </div>
            );
          })}
        </div>
        <div className="mt-4 text-sm text-muted-foreground">
          Promedio global: <span className="text-slate-200">{formatScore(summary.rating_mean)}</span> | Rango de ratings: {summary.rating_min} a {summary.rating_max} | Generos detectados: {summary.genres.length}
        </div>
      </CardContent>
    </Card>
  );
}
