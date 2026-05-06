"use client";

import { useDeferredValue, useEffect, useState, useTransition } from "react";
import { AlertCircle, DatabaseZap, Film, Loader2, ServerCrash, Sparkles } from "lucide-react";

import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Separator } from "@/components/ui/separator";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { api } from "@/lib/api";
import type {
  DatasetSummary,
  HealthResponse,
  MemoryItemItemResponse,
  MemoryUserUserResponse,
  ModelRecommendationResponse,
  ModelStatus,
  MovieInfo,
  RatingInfo,
  SimilarMovieResponse,
  UserInfo
} from "@/lib/types";
import { formatNumber, formatScore } from "@/lib/utils";

import { ComparisonPanel } from "./comparison-panel";
import { DatasetOverview } from "./dataset-overview";
import { MemoryItemPanel } from "./memory-item-panel";
import { MemoryUserPanel } from "./memory-user-panel";
import { ModelPanel } from "./model-panel";
import { MovieSearchPanel } from "./movie-search-panel";
import { TrainingPanel } from "./training-panel";
import { UserRatingsPanel } from "./user-ratings-panel";

const trainDefaults = {
  n_factors: 32,
  n_epochs: 15,
  learning_rate: 0.01,
  regularization: 0.05,
  test_size: 0.2,
  random_state: 42
};

export function AppDashboard() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [summary, setSummary] = useState<DatasetSummary | null>(null);
  const [users, setUsers] = useState<UserInfo[]>([]);
  const [selectedUser, setSelectedUser] = useState<number | null>(null);
  const [ratings, setRatings] = useState<RatingInfo[]>([]);
  const [memoryUser, setMemoryUser] = useState<MemoryUserUserResponse | null>(null);
  const [memoryItem, setMemoryItem] = useState<MemoryItemItemResponse | null>(null);
  const [modelStatus, setModelStatus] = useState<ModelStatus | null>(null);
  const [modelRecommendations, setModelRecommendations] = useState<ModelRecommendationResponse | null>(null);
  const [searchQuery, setSearchQuery] = useState("");
  const deferredSearchQuery = useDeferredValue(searchQuery);
  const [movieResults, setMovieResults] = useState<MovieInfo[]>([]);
  const [similarMovies, setSimilarMovies] = useState<SimilarMovieResponse | null>(null);

  const [initialLoading, setInitialLoading] = useState(true);
  const [userLoading, setUserLoading] = useState(false);
  const [searchLoading, setSearchLoading] = useState(false);
  const [similarLoading, setSimilarLoading] = useState(false);
  const [modelLoading, setModelLoading] = useState(false);
  const [trainingLoading, setTrainingLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [modelError, setModelError] = useState<string | null>(null);
  const [trainingError, setTrainingError] = useState<string | null>(null);
  const [isPending, startTransition] = useTransition();

  useEffect(() => {
    let cancelled = false;

    async function loadInitialData() {
      setInitialLoading(true);
      setError(null);
      try {
        const [healthPayload, summaryPayload, usersPayload, modelStatusPayload] = await Promise.all([
          api.health(),
          api.summary(),
          api.users(),
          api.modelStatus()
        ]);
        if (cancelled) return;
        setHealth(healthPayload);
        setSummary(summaryPayload);
        setUsers(usersPayload);
        setModelStatus(modelStatusPayload);
        setSelectedUser(usersPayload[0]?.user_id ?? 1);
      } catch (loadError) {
        if (!cancelled) {
          setError(loadError instanceof Error ? loadError.message : "No se pudo conectar con FastAPI.");
        }
      } finally {
        if (!cancelled) setInitialLoading(false);
      }
    }

    loadInitialData();
    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    if (!selectedUser) return;
    const userId = selectedUser;
    let cancelled = false;

    async function loadUserData() {
      setUserLoading(true);
      setModelError(null);
      try {
        const [ratingsPayload, memoryUserPayload, memoryItemPayload] = await Promise.all([
          api.userRatings(userId, 18),
          api.memoryUserUser(userId, 10),
          api.memoryItemItem(userId, 10)
        ]);
        if (cancelled) return;
        setRatings(ratingsPayload);
        setMemoryUser(memoryUserPayload);
        setMemoryItem(memoryItemPayload);
      } catch (loadError) {
        if (!cancelled) setError(loadError instanceof Error ? loadError.message : "Error cargando recomendaciones.");
      } finally {
        if (!cancelled) setUserLoading(false);
      }
    }

    loadUserData();
    return () => {
      cancelled = true;
    };
  }, [selectedUser]);

  useEffect(() => {
    if (!selectedUser || !modelStatus?.trained) {
      setModelRecommendations(null);
      return;
    }
    const userId = selectedUser;
    let cancelled = false;

    async function loadModelRecommendations() {
      setModelLoading(true);
      setModelError(null);
      try {
        const payload = await api.modelRecommendations(userId, 10);
        if (!cancelled) setModelRecommendations(payload);
      } catch (loadError) {
        if (!cancelled) setModelError(loadError instanceof Error ? loadError.message : "Error cargando modelo.");
      } finally {
        if (!cancelled) setModelLoading(false);
      }
    }

    loadModelRecommendations();
    return () => {
      cancelled = true;
    };
  }, [selectedUser, modelStatus?.trained]);

  useEffect(() => {
    const query = deferredSearchQuery.trim();
    let cancelled = false;
    if (query.length < 2) {
      setMovieResults([]);
      return;
    }

    async function search() {
      setSearchLoading(true);
      try {
        const payload = await api.searchMovies(query, 10);
        if (!cancelled) setMovieResults(payload);
      } catch {
        if (!cancelled) setMovieResults([]);
      } finally {
        if (!cancelled) setSearchLoading(false);
      }
    }

    search();
    return () => {
      cancelled = true;
    };
  }, [deferredSearchQuery]);

  async function handleSelectSimilar(movieId: number) {
    setSimilarLoading(true);
    try {
      const payload = await api.similarMovies(movieId, 10);
      setSimilarMovies(payload);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "No se pudieron calcular peliculas similares.");
    } finally {
      setSimilarLoading(false);
    }
  }

  async function handleTrainModel() {
    if (!selectedUser) return;
    const userId = selectedUser;
    setTrainingLoading(true);
    setTrainingError(null);
    setModelError(null);
    try {
      const metrics = await api.trainModel(trainDefaults);
      setModelStatus({ trained: true, training: false, metrics });
      const payload = await api.modelRecommendations(userId, 10);
      setModelRecommendations(payload);
      const healthPayload = await api.health();
      setHealth(healthPayload);
    } catch (trainError) {
      setTrainingError(trainError instanceof Error ? trainError.message : "No se pudo entrenar el modelo.");
    } finally {
      setTrainingLoading(false);
    }
  }

  const selectedUserInfo = users.find((user) => user.user_id === selectedUser);

  return (
    <main className="dashboard-grid min-h-screen overflow-hidden bg-[radial-gradient(circle_at_top_left,rgba(45,212,191,0.22),transparent_32%),radial-gradient(circle_at_90%_10%,rgba(251,191,36,0.16),transparent_28%),#020617] px-4 py-6 text-slate-100 sm:px-6 lg:px-8">
      <div className="mx-auto flex max-w-7xl flex-col gap-6">
        <section className="relative overflow-hidden rounded-[2rem] border border-slate-800/80 bg-slate-950/80 p-6 shadow-glow md:p-8">
          <div className="absolute right-8 top-8 hidden h-36 w-36 rounded-full border border-cyan-300/20 bg-cyan-300/10 blur-2xl md:block" />
          <div className="relative flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
            <div className="max-w-3xl">
              <Badge className="mb-4 bg-cyan-300 text-slate-950">Next.js + FastAPI + MovieLens</Badge>
              <h1 className="text-4xl font-black tracking-tight text-slate-50 md:text-6xl">
                Sistema de recomendacion colaborativa
              </h1>
              <p className="mt-4 max-w-2xl text-base leading-7 text-slate-300 md:text-lg">
                Dashboard funcional con filtrado usuario-usuario, filtrado item-item y factorizacion matricial entrenada sobre el dataset real.
              </p>
            </div>
            <div className="grid min-w-[280px] gap-3 rounded-2xl border border-slate-800 bg-slate-900/60 p-4">
              <div className="flex items-center justify-between gap-3">
                <div className="flex items-center gap-2 text-sm text-muted-foreground">
                  <DatabaseZap className="h-4 w-4 text-cyan-300" />
                  API
                </div>
                <span className="text-sm font-semibold text-emerald-200">{health?.status === "ok" ? "Activa" : "Pendiente"}</span>
              </div>
              <Separator />
              <div className="flex items-center justify-between gap-3">
                <div className="flex items-center gap-2 text-sm text-muted-foreground">
                  <Film className="h-4 w-4 text-amber-300" />
                  Usuario actual
                </div>
                <span className="text-sm font-semibold text-slate-100">{selectedUser ? `#${selectedUser}` : "-"}</span>
              </div>
              <div className="text-xs text-muted-foreground">
                Backend esperado: <span className="text-slate-300">{api.url}</span>
              </div>
            </div>
          </div>
        </section>

        {error ? (
          <Alert variant="destructive" className="border-red-400/40 bg-red-950/60">
            <ServerCrash className="h-4 w-4" />
            <AlertTitle>No se pudo completar una operacion</AlertTitle>
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        ) : null}

        <DatasetOverview summary={summary} health={health} loading={initialLoading} />

        <section className="grid gap-4 lg:grid-cols-[0.72fr_1.28fr]">
          <Card className="glass-panel border-slate-800/80">
            <CardHeader>
              <CardTitle className="text-xl">Control de usuario</CardTitle>
              <CardDescription>Selecciona un usuario real del dataset para generar recomendaciones.</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <Select
                value={selectedUser ? String(selectedUser) : undefined}
                onValueChange={(value) => startTransition(() => setSelectedUser(Number(value)))}
                disabled={initialLoading || users.length === 0}
              >
                <SelectTrigger>
                  <SelectValue placeholder="Seleccionar usuario" />
                </SelectTrigger>
                <SelectContent>
                  {users.map((user) => (
                    <SelectItem key={user.user_id} value={String(user.user_id)}>
                      Usuario {user.user_id} | {user.ratings_count} ratings
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>

              {selectedUserInfo ? (
                <div className="grid gap-3 sm:grid-cols-2">
                  <div className="rounded-xl border border-slate-800 bg-slate-950/45 p-3">
                    <div className="text-xs text-muted-foreground">Ratings del usuario</div>
                    <div className="mt-1 text-2xl font-bold text-slate-100">{formatNumber(selectedUserInfo.ratings_count)}</div>
                  </div>
                  <div className="rounded-xl border border-slate-800 bg-slate-950/45 p-3">
                    <div className="text-xs text-muted-foreground">Promedio personal</div>
                    <div className="mt-1 text-2xl font-bold text-slate-100">{formatScore(selectedUserInfo.average_rating)}</div>
                  </div>
                </div>
              ) : null}

              {isPending || userLoading ? (
                <div className="flex items-center gap-2 rounded-lg border border-cyan-400/20 bg-cyan-400/10 p-3 text-sm text-cyan-100">
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Actualizando recomendaciones...
                </div>
              ) : null}
            </CardContent>
          </Card>

          <TrainingPanel status={modelStatus} loading={trainingLoading} error={trainingError} onTrain={handleTrainModel} />
        </section>

        <Tabs defaultValue="memory-user" className="space-y-4">
          <TabsList className="grid h-auto w-full grid-cols-2 gap-1 bg-slate-900/80 p-1 lg:grid-cols-5">
            <TabsTrigger value="memory-user">Usuario-Usuario</TabsTrigger>
            <TabsTrigger value="memory-item">Item-Item</TabsTrigger>
            <TabsTrigger value="model">Modelo</TabsTrigger>
            <TabsTrigger value="similar">Similitud</TabsTrigger>
            <TabsTrigger value="comparison">Comparacion</TabsTrigger>
          </TabsList>

          <TabsContent value="memory-user" className="space-y-4">
            <UserRatingsPanel ratings={ratings} loading={userLoading} />
            <MemoryUserPanel data={memoryUser} loading={userLoading} />
          </TabsContent>

          <TabsContent value="memory-item" className="space-y-4">
            <UserRatingsPanel ratings={ratings} loading={userLoading} />
            <MemoryItemPanel data={memoryItem} loading={userLoading} />
          </TabsContent>

          <TabsContent value="model" className="space-y-4">
            <ModelPanel status={modelStatus} data={modelRecommendations} loading={modelLoading} error={modelError} />
          </TabsContent>

          <TabsContent value="similar" className="space-y-4">
            <MovieSearchPanel
              query={searchQuery}
              onQueryChange={setSearchQuery}
              movies={movieResults}
              similar={similarMovies}
              loading={searchLoading}
              similarLoading={similarLoading}
              onSelectMovie={handleSelectSimilar}
            />
          </TabsContent>

          <TabsContent value="comparison" className="space-y-4">
            {!modelStatus?.trained ? (
              <Alert className="border-amber-400/30 bg-amber-400/10 text-amber-100">
                <AlertCircle className="h-4 w-4" />
                <AlertTitle>Comparacion parcial</AlertTitle>
                <AlertDescription>Entrena el modelo para comparar tambien la factorizacion matricial.</AlertDescription>
              </Alert>
            ) : null}
            <ComparisonPanel userUser={memoryUser} itemItem={memoryItem} model={modelRecommendations} />
          </TabsContent>
        </Tabs>

        <footer className="rounded-2xl border border-slate-800 bg-slate-950/70 p-5 text-sm text-muted-foreground">
          <div className="flex flex-col gap-2 md:flex-row md:items-center md:justify-between">
            <div className="flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-cyan-300" />
              Implementacion completa: memoria usuario-usuario, memoria item-item y modelo SVD-like.
            </div>
            <div>MovieLens real | Next.js | shadcn/ui | FastAPI</div>
          </div>
        </footer>
      </div>
    </main>
  );
}
