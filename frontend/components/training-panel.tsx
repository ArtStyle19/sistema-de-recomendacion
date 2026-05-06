import { Brain, Loader2 } from "lucide-react";

import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import type { ModelStatus } from "@/lib/types";
import { formatNumber, formatScore } from "@/lib/utils";

type TrainingPanelProps = {
  status: ModelStatus | null;
  loading: boolean;
  error: string | null;
  onTrain: () => void;
};

export function TrainingPanel({ status, loading, error, onTrain }: TrainingPanelProps) {
  const metrics = status?.metrics;
  const trained = Boolean(status?.trained);
  const quality = metrics?.rmse ? Math.max(0, Math.min(100, 100 - metrics.rmse * 18)) : 0;

  return (
    <Card className="glass-panel border-slate-800/80">
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-xl">
          <Brain className="h-5 w-5 text-fuchsia-300" />
          Modelo de factorizacion matricial
        </CardTitle>
        <CardDescription>Entrena el modelo basado en factores latentes con el dataset real.</CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid gap-3 sm:grid-cols-3">
          <div className="rounded-xl border border-slate-800 bg-slate-950/45 p-3">
            <div className="text-xs text-muted-foreground">RMSE</div>
            <div className="mt-1 text-2xl font-bold text-slate-100">{formatScore(metrics?.rmse)}</div>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-950/45 p-3">
            <div className="text-xs text-muted-foreground">MAE</div>
            <div className="mt-1 text-2xl font-bold text-slate-100">{formatScore(metrics?.mae)}</div>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-950/45 p-3">
            <div className="text-xs text-muted-foreground">Entrenamiento</div>
            <div className="mt-1 text-2xl font-bold text-slate-100">
              {metrics?.training_seconds ? `${formatNumber(metrics.training_seconds, 1)}s` : "-"}
            </div>
          </div>
        </div>

        {trained ? (
          <div className="space-y-2">
            <div className="flex items-center justify-between text-sm">
              <span className="text-muted-foreground">Calidad predictiva estimada</span>
              <span className="font-semibold text-cyan-200">{formatNumber(quality, 0)}%</span>
            </div>
            <Progress value={quality} />
            <div className="text-xs text-muted-foreground">
              Factores: {metrics?.n_factors ?? "-"} | Epocas: {metrics?.epochs ?? "-"} | Train/Test: {formatNumber(metrics?.train_size)} / {formatNumber(metrics?.test_size)}
            </div>
          </div>
        ) : (
          <Alert className="border-amber-400/30 bg-amber-400/10 text-amber-100">
            <AlertTitle>Modelo no entrenado</AlertTitle>
            <AlertDescription>Presiona entrenar para habilitar recomendaciones basadas en modelo y metricas RMSE/MAE.</AlertDescription>
          </Alert>
        )}

        {error ? (
          <Alert variant="destructive">
            <AlertTitle>Error de entrenamiento</AlertTitle>
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        ) : null}

        <Button onClick={onTrain} disabled={loading} className="w-full bg-cyan-300 text-slate-950 hover:bg-cyan-200">
          {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Brain className="h-4 w-4" />}
          {loading ? "Entrenando modelo..." : trained ? "Reentrenar modelo" : "Entrenar modelo"}
        </Button>
      </CardContent>
    </Card>
  );
}
