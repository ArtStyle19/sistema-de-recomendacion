import { BrainCircuit } from "lucide-react";

import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import type { ModelRecommendationResponse, ModelStatus } from "@/lib/types";

import { RecommendationCard } from "./recommendation-card";

type ModelPanelProps = {
  status: ModelStatus | null;
  data: ModelRecommendationResponse | null;
  loading: boolean;
  error: string | null;
};

export function ModelPanel({ status, data, loading, error }: ModelPanelProps) {
  if (!status?.trained) {
    return (
      <Card className="glass-panel border-slate-800/80">
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-xl">
            <BrainCircuit className="h-5 w-5 text-fuchsia-300" />
            Recomendacion basada en modelo
          </CardTitle>
          <CardDescription>Factorizacion matricial con sesgos y factores latentes.</CardDescription>
        </CardHeader>
        <CardContent>
          <Alert className="border-fuchsia-400/30 bg-fuchsia-400/10 text-fuchsia-100">
            <AlertTitle>Primero entrena el modelo</AlertTitle>
            <AlertDescription>Cuando el entrenamiento termine se mostraran recomendaciones predichas para el usuario seleccionado.</AlertDescription>
          </Alert>
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="space-y-4">
      {error ? (
        <Alert variant="destructive">
          <AlertTitle>No se pudieron cargar recomendaciones del modelo</AlertTitle>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      ) : null}
      <RecommendationCard
        title="Recomendaciones por factorizacion matricial"
        description="Predicciones aprendidas por el modelo: media global, sesgo de usuario, sesgo de pelicula y factores latentes."
        recommendations={data?.recommendations ?? []}
        loading={loading}
        scoreLabel="Rating predicho"
      />
    </div>
  );
}
