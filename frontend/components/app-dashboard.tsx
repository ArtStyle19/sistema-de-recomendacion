"use client";

import { useDeferredValue, useCallback, useEffect, useRef, useState } from "react";
import {
  AlertCircle,
  BarChart3,
  BrainCircuit,
  ChartNoAxesCombined,
  ChevronDown,
  DatabaseZap,
  Film,
  GitCompareArrows,
  Loader2,
  Network,
  Search,
  ServerCrash,
  Sparkles,
  Star,
  TrendingUp,
  Users
} from "lucide-react";

import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Separator } from "@/components/ui/separator";
import { Skeleton } from "@/components/ui/skeleton";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { api } from "@/lib/api";
import type {
  DatasetSummary, HealthResponse, MemoryItemItemResponse, MemoryUserUserResponse,
  ModelRecommendationResponse, ModelStatus, MovieInfo, RatingInfo,
  SimilarMovieResponse, UserInfo
} from "@/lib/types";
import { formatNumber, formatScore } from "@/lib/utils";

import { Sidebar, type SectionKey } from "./sidebar";
import { GenreBadges } from "./recommendation-card";

/* ========================================================================= */
const trainDefaults = { n_factors: 32, n_epochs: 15, learning_rate: 0.01, regularization: 0.05, test_size: 0.2, random_state: 42 };

function SkeletonRow({ cols = 4 }: { cols?: number }) {
  return (
    <div className="grid gap-3" style={{ gridTemplateColumns: `repeat(${cols}, 1fr)` }}>
      {Array.from({ length: cols }).map((_, i) => (
        <Skeleton key={i} className="h-16 rounded-xl bg-white/[0.04]" />
      ))}
    </div>
  );
}

/* ---- Metric tile ---- */
function MetricTile({
  label, value, sub, icon: Icon, color
}: {
  label: string; value: string; sub?: string;
  icon: React.ComponentType<React.SVGProps<SVGSVGElement>>;
  color: string;
}) {
  return (
    <div className="metric-tile p-4">
      <div className="flex items-center justify-between gap-2">
        <span className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">{label}</span>
        <Icon className={`h-4 w-4 ${color}`} />
      </div>
      <div className="mt-2 text-2xl font-extrabold tracking-tight text-white">{value}</div>
      {sub ? <div className="mt-0.5 text-[11px] text-slate-500">{sub}</div> : null}
    </div>
  );
}

/* ---- Orb decoration ---- */
function Orb({ className }: { className: string }) {
  return <div className={`orb ${className}`} />;
}

/* ---- Small recommendation row used in comparison ---- */
function MiniRecRow({ item, accent }: { item: { movie_id: number; title: string; genres: string[]; score: number; explanation: string }; accent: string }) {
  return (
    <div className="flex items-center justify-between gap-3 rounded-xl bg-white/[0.02] p-3 ring-1 ring-white/5">
      <div className="min-w-0 flex-1">
        <div className="truncate text-sm font-semibold text-white">{item.title}</div>
        <div className="mt-1"><GenreBadges genres={item.genres} limit={2} /></div>
        <div className="mt-1 text-[10px] leading-relaxed text-slate-500">{item.explanation}</div>
      </div>
      <div className={`shrink-0 rounded-full px-3 py-1.5 text-sm font-bold tabular-nums ${accent}`}>
        {formatScore(item.score)}
      </div>
    </div>
  );
}

/* ---- Recommendation table ---- */
function RecTable({
  icon: Icon, title, desc, items, loading, scoreLabel, accentBadge, emptyText
}: {
  icon: React.ComponentType<React.SVGProps<SVGSVGElement>>;
  title: string; desc: string;
  items: Array<{ movie_id: number; title: string; genres: string[]; score: number; support: number; average_rating: number | null; explanation: string }>;
  loading: boolean; scoreLabel: string; accentBadge: string; emptyText: string;
}) {
  return (
    <div className="glass p-5">
      <div className="mb-4 flex items-center gap-2.5">
        <Icon className={`h-5 w-5 ${accentBadge.includes("violet") ? "text-violet-400" : accentBadge.includes("amber") ? "text-amber-400" : "text-cyan-400"}`} />
        <div>
          <h4 className="text-base font-bold text-white">{title}</h4>
          <p className="text-xs text-slate-400">{desc}</p>
        </div>
      </div>

      {loading ? (
        <div className="space-y-2">{Array.from({ length: 5 }).map((_, i) => <Skeleton key={i} className="h-12 w-full bg-white/[0.04]" />)}</div>
      ) : items.length === 0 ? (
        <div className="rounded-xl border border-dashed border-white/10 p-8 text-center text-sm text-slate-500">{emptyText}</div>
      ) : (
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead className="text-[10px] font-semibold uppercase tracking-widest text-slate-500">Pelicula</TableHead>
              <TableHead className="hidden text-[10px] font-semibold uppercase tracking-widest text-slate-500 md:table-cell">Generos</TableHead>
              <TableHead className="text-right text-[10px] font-semibold uppercase tracking-widest text-slate-500">{scoreLabel}</TableHead>
              <TableHead className="hidden text-right text-[10px] font-semibold uppercase tracking-widest text-slate-500 lg:table-cell">Soporte</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {items.map((item) => (
              <TableRow key={item.movie_id} className="row-glass">
                <TableCell>
                  <div className="text-sm font-medium text-white">{item.title}</div>
                  <div className="mt-0.5 text-[10px] text-slate-500">{item.explanation}</div>
                </TableCell>
                <TableCell className="hidden md:table-cell"><GenreBadges genres={item.genres} limit={2} /></TableCell>
                <TableCell className="text-right">
                  <span className="text-sm font-bold tabular-nums text-amber-200">{formatScore(item.score)}</span>
                  {item.average_rating != null && <div className="text-[10px] text-slate-500">avg {formatScore(item.average_rating)}</div>}
                </TableCell>
                <TableCell className="hidden text-right text-sm tabular-nums text-slate-500 lg:table-cell">{formatNumber(item.support)}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      )}
    </div>
  );
}

/* ========================================================================= */
export function AppDashboard() {
  /* ---- state ---- */
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [summary, setSummary] = useState<DatasetSummary | null>(null);
  const [users, setUsers] = useState<UserInfo[]>([]);
  const [selUser, setSelUser] = useState<number | null>(null);
  const [ratings, setRatings] = useState<RatingInfo[]>([]);
  const [memUU, setMemUU] = useState<MemoryUserUserResponse | null>(null);
  const [memII, setMemII] = useState<MemoryItemItemResponse | null>(null);
  const [modelStatus, setModelStatus] = useState<ModelStatus | null>(null);
  const [modelRecs, setModelRecs] = useState<ModelRecommendationResponse | null>(null);
  const [searchQ, setSearchQ] = useState("");
  const deferredQ = useDeferredValue(searchQ);
  const [movies, setMovies] = useState<MovieInfo[]>([]);
  const [similar, setSimilar] = useState<SimilarMovieResponse | null>(null);

  const [initLoading, setInitLoading] = useState(true);
  const [userLoading, setUserLoading] = useState(false);
  const [modelLoading, setModelLoading] = useState(false);
  const [trainLoading, setTrainLoading] = useState(false);
  const [searchLoading, setSearchLoading] = useState(false);
  const [simLoading, setSimLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [trainError, setTrainError] = useState<string | null>(null);
  const [activeSection, setActiveSection] = useState<SectionKey>("hero");

  const sectionRefs = useRef<Record<SectionKey, HTMLElement | null>>({
    hero: null, dataset: null, control: null, "memory-user": null,
    "memory-item": null, model: null, similarity: null, comparison: null
  });

  /* ---- data loading ---- */
  useEffect(() => {
    let c = false;
    (async () => {
      setInitLoading(true); setError(null);
      try {
        const [h, s, u, ms] = await Promise.all([api.health(), api.summary(), api.users(), api.modelStatus()]);
        if (c) return;
        setHealth(h); setSummary(s); setUsers(u); setModelStatus(ms);
        if (u.length) setSelUser(u[0].user_id);
      } catch (e) { if (!c) setError(e instanceof Error ? e.message : "Error conectando a FastAPI."); }
      finally { if (!c) setInitLoading(false); }
    })();
    return () => { c = true; };
  }, []);

  useEffect(() => {
    if (!selUser) return;
    const uid = selUser; let c = false;
    (async () => {
      setUserLoading(true);
      try {
        const [r, uu, ii] = await Promise.all([api.userRatings(uid, 18), api.memoryUserUser(uid, 10), api.memoryItemItem(uid, 10)]);
        if (c) return;
        setRatings(r); setMemUU(uu); setMemII(ii);
      } catch (e) { if (!c) setError(e instanceof Error ? e.message : "Error cargando recomendaciones."); }
      finally { if (!c) setUserLoading(false); }
    })();
    return () => { c = true; };
  }, [selUser]);

  useEffect(() => {
    if (!selUser || !modelStatus?.trained) { setModelRecs(null); return; }
    const uid = selUser; let c = false;
    (async () => {
      setModelLoading(true);
      try { const p = await api.modelRecommendations(uid, 10); if (!c) setModelRecs(p); }
      catch { /* noop */ }
      finally { if (!c) setModelLoading(false); }
    })();
    return () => { c = true; };
  }, [selUser, modelStatus?.trained]);

  useEffect(() => {
    const q = deferredQ.trim(); let c = false;
    if (q.length < 2) { setMovies([]); return; }
    (async () => {
      setSearchLoading(true);
      try { const p = await api.searchMovies(q, 8); if (!c) setMovies(p); }
      catch { if (!c) setMovies([]); }
      finally { if (!c) setSearchLoading(false); }
    })();
    return () => { c = true; };
  }, [deferredQ]);

  /* ---- actions ---- */
  const handleSimilar = useCallback(async (mid: number) => {
    setSimLoading(true);
    try { const p = await api.similarMovies(mid, 10); setSimilar(p); }
    catch (e) { setError(e instanceof Error ? e.message : "Error calculando similares."); }
    finally { setSimLoading(false); }
  }, []);

  const handleTrain = useCallback(async () => {
    if (!selUser) return;
    const uid = selUser;
    setTrainLoading(true); setTrainError(null);
    try {
      const m = await api.trainModel(trainDefaults);
      setModelStatus({ trained: true, training: false, metrics: m });
      const p = await api.modelRecommendations(uid, 10);
      setModelRecs(p);
      setHealth(await api.health());
    } catch (e) { setTrainError(e instanceof Error ? e.message : "Error entrenando modelo."); }
    finally { setTrainLoading(false); }
  }, [selUser]);

  const navigateTo = useCallback((s: SectionKey) => {
    setActiveSection(s);
    const el = sectionRefs.current[s];
    el?.scrollIntoView({ behavior: "smooth", block: "start" });
  }, []);

  /* Intersection observer */
  useEffect(() => {
    const obs = new IntersectionObserver(
      (entries) => {
        for (const e of entries) {
          if (e.isIntersecting) {
            const k = e.target.getAttribute("data-s") as SectionKey;
            if (k) setActiveSection(k);
          }
        }
      },
      { rootMargin: "-8% 0px -72% 0px", threshold: 0.08 }
    );
    Object.values(sectionRefs.current).forEach(el => el && obs.observe(el));
    return () => obs.disconnect();
  }, [initLoading]);

  /* ---- derived ---- */
  const userInfo = users.find(u => u.user_id === selUser);
  const modelQual = modelStatus?.metrics?.rmse ? Math.max(0, Math.min(100, 100 - modelStatus.metrics.rmse * 18)) : 0;

  /* ---- render ---- */
  return (
    <div className="relative min-h-screen bg-[#0a0820] bg-noise overflow-x-hidden">

      {/* === BACKGROUND ORBS === */}
      <Orb className="left-[-10%] top-[-8%] h-[700px] w-[700px] bg-violet-500/25" />
      <Orb className="left-[50%] top-[20%] h-[500px] w-[500px] bg-amber-400/15" />
      <Orb className="right-[-8%] top-[40%] h-[550px] w-[550px] bg-cyan-400/18" />
      <Orb className="left-[20%] bottom-[-10%] h-[450px] w-[450px] bg-violet-600/15" />
      <Orb className="right-[30%] bottom-[-5%] h-[600px] w-[600px] bg-amber-500/10" />

      <Sidebar activeSection={activeSection} onNavigate={navigateTo} />

      <main className="ml-0 lg:ml-[256px]">
        <div className="mx-auto max-w-7xl px-5 py-8 sm:px-8 lg:px-10 space-y-10">

          {/* ==================== HERO ==================== */}
          <section ref={el => { sectionRefs.current.hero = el; }} data-s="hero" className="relative">
            <Orb className="right-[10%] top-[-20%] h-[350px] w-[350px] bg-violet-400/20" />

            <div className="glass-strong relative z-10 p-8 md:p-10">
              <div className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
                <div className="max-w-2xl">
                  <Badge className="mb-3 bg-violet-500/15 text-violet-300 border-violet-500/20">
                    Next.js + FastAPI + MovieLens
                  </Badge>
                  <h1 className="text-4xl font-extrabold tracking-tight text-white md:text-5xl">
                    Sistema de{" "}
                    <span className="text-glow-purple">Recomendacion<br />Colaborativa</span>
                  </h1>
                  <p className="mt-4 max-w-xl text-base leading-relaxed text-slate-300">
                    Dashboard que implementa los tres enfoques principales de filtrado colaborativo usando el dataset real MovieLens.
                    Selecciona un usuario, entrena el modelo y compara resultados en tiempo real.
                  </p>
                  <div className="mt-5 flex flex-wrap gap-2">
                    {["Usuario-Usuario", "Item-Item", "Factorizacion Matricial", "RMSE / MAE"].map(t => (
                      <Badge key={t} variant="outline" className="border-white/10 bg-white/[0.02] text-slate-300 text-xs">{t}</Badge>
                    ))}
                  </div>
                </div>

                <div className="grid min-w-[260px] gap-3 rounded-2xl border border-white/8 bg-white/[0.02] p-4 backdrop-blur">
                  <div className="flex items-center justify-between gap-3">
                    <span className="text-xs text-slate-400">API</span>
                    <div className="flex items-center gap-2">
                      <span className={`h-2 w-2 rounded-full ${health?.status === "ok" ? "bg-emerald-400 shadow-[0_0_8px_rgba(52,211,153,0.5)]" : "bg-red-400"}`} />
                      <span className="text-sm font-semibold text-white">{health?.status === "ok" ? "Conectada" : "Offline"}</span>
                    </div>
                  </div>
                  <Separator className="bg-white/5" />
                  <div className="flex items-center justify-between gap-3">
                    <span className="text-xs text-slate-400">Modelo</span>
                    <span className={`badge-glass px-2.5 py-0.5 text-xs font-semibold ${modelStatus?.trained ? "text-emerald-200" : "text-slate-500"}`}>
                      {modelStatus?.trained ? "Entrenado" : "Sin entrenar"}
                    </span>
                  </div>
                  <div className="text-[10px] text-slate-600 mt-1">{api.url}</div>
                </div>
              </div>
            </div>
          </section>

          {/* ==================== ERROR ==================== */}
          {error && (
            <Alert variant="destructive" className="border-red-400/15 bg-red-950/30 backdrop-blur">
              <ServerCrash className="h-4 w-4" />
              <AlertTitle className="text-sm font-semibold">Error de conexion</AlertTitle>
              <AlertDescription className="text-xs">{error}</AlertDescription>
            </Alert>
          )}

          {/* ==================== DATASET ==================== */}
          <section ref={el => { sectionRefs.current.dataset = el; }} data-s="dataset" className="relative">
            <Orb className="left-[-30%] top-[50%] h-[300px] w-[300px] bg-amber-400/12" />

            <div className="relative z-10 mb-5">
              <h2 className="text-2xl font-extrabold tracking-tight text-white">Dataset MovieLens</h2>
              <p className="mt-1 text-sm text-slate-400">
                {summary ? `${formatNumber(summary.total_ratings)} calificaciones de ${formatNumber(summary.total_users)} usuarios sobre ${formatNumber(summary.total_movies)} peliculas.` : "Cargando estadisticas..."}
              </p>
            </div>

            {initLoading ? <SkeletonRow cols={5} /> : summary ? (
              <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
                <MetricTile label="Ratings" value={formatNumber(summary.total_ratings)} icon={DatabaseZap} color="text-cyan-400" sub="calificaciones" />
                <MetricTile label="Peliculas" value={formatNumber(summary.total_movies)} icon={Film} color="text-amber-400" sub="en catalogo" />
                <MetricTile label="Usuarios" value={formatNumber(summary.total_users)} icon={Users} color="text-emerald-400" sub="activos" />
                <MetricTile label="Densidad" value={`${formatScore(summary.matrix_density_percent)}%`} icon={ChartNoAxesCombined} color="text-violet-400" sub="matriz" />
                <MetricTile label="Promedio" value={formatScore(summary.rating_mean)} icon={TrendingUp} color="text-sky-400" sub={`${summary.rating_min} – ${summary.rating_max}`} />
              </div>
            ) : null}

            {summary && (
              <div className="mt-3 flex flex-wrap gap-1.5">
                <span className="text-[10px] font-semibold uppercase tracking-wider text-slate-500 self-center mr-2">Generos:</span>
                {summary.genres.map(g => (
                  <Badge key={g} variant="outline" className="border-white/10 bg-white/[0.02] text-[10px] text-slate-400">{g}</Badge>
                ))}
              </div>
            )}
          </section>

          {/* ==================== CONTROL ==================== */}
          <section ref={el => { sectionRefs.current.control = el; }} data-s="control">
            <h2 className="mb-5 text-2xl font-extrabold tracking-tight text-white">Panel de Control</h2>

            <div className="grid gap-5 lg:grid-cols-2">
              {/* User selector */}
              <div className="glass p-5">
                <div className="mb-4 flex items-center gap-2.5">
                  <Star className="h-5 w-5 text-amber-400" />
                  <div>
                    <h4 className="text-base font-bold text-white">Seleccionar Usuario</h4>
                    <p className="text-xs text-slate-400">Elige un usuario real del dataset para personalizar las recomendaciones.</p>
                  </div>
                </div>

                <Select
                  value={selUser ? String(selUser) : undefined}
                  onValueChange={v => setSelUser(Number(v))}
                  disabled={initLoading}
                >
                  <SelectTrigger className="bg-white/[0.03] border-white/10 text-white">
                    <SelectValue placeholder="Elegir usuario..." />
                  </SelectTrigger>
                  <SelectContent>
                    {users.map(u => (
                      <SelectItem key={u.user_id} value={String(u.user_id)}>
                        Usuario {u.user_id} — {u.ratings_count} ratings — avg {formatScore(u.average_rating)}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>

                {userInfo && (
                  <div className="mt-4 grid grid-cols-2 gap-3">
                    <div className="rounded-xl border border-white/8 bg-white/[0.02] p-3">
                      <div className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">Ratings</div>
                      <div className="mt-1 text-xl font-extrabold text-white tabular-nums">{formatNumber(userInfo.ratings_count)}</div>
                    </div>
                    <div className="rounded-xl border border-white/8 bg-white/[0.02] p-3">
                      <div className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">Promedio</div>
                      <div className="mt-1 text-xl font-extrabold text-amber-200 tabular-nums">{formatScore(userInfo.average_rating)}</div>
                    </div>
                  </div>
                )}

                {userLoading && (
                  <div className="mt-4 flex items-center gap-2 rounded-lg border border-violet-500/15 bg-violet-500/5 p-3 text-sm text-violet-200/80">
                    <Loader2 className="h-4 w-4 animate-spin" />
                    Actualizando recomendaciones...
                  </div>
                )}
              </div>

              {/* Training */}
              <div className="glass p-5 relative">
                <Orb className="right-[-40%] bottom-[-30%] h-[250px] w-[250px] bg-violet-500/10" />

                <div className="relative z-10 mb-4 flex items-center gap-2.5">
                  <BrainCircuit className="h-5 w-5 text-violet-400" />
                  <div>
                    <h4 className="text-base font-bold text-white">Entrenar Modelo</h4>
                    <p className="text-xs text-slate-400">Factorizacion matricial con SGD. Entrena para habilitar predicciones.</p>
                  </div>
                </div>

                <div className="grid grid-cols-3 gap-3 mb-4">
                  <div className="rounded-xl border border-white/8 bg-white/[0.02] p-3 text-center">
                    <div className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">RMSE</div>
                    <div className="mt-1 text-lg font-extrabold text-white tabular-nums">{formatScore(modelStatus?.metrics?.rmse)}</div>
                  </div>
                  <div className="rounded-xl border border-white/8 bg-white/[0.02] p-3 text-center">
                    <div className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">MAE</div>
                    <div className="mt-1 text-lg font-extrabold text-white tabular-nums">{formatScore(modelStatus?.metrics?.mae)}</div>
                  </div>
                  <div className="rounded-xl border border-white/8 bg-white/[0.02] p-3 text-center">
                    <div className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">Tiempo</div>
                    <div className="mt-1 text-lg font-extrabold text-white tabular-nums">
                      {modelStatus?.metrics?.training_seconds ? `${formatNumber(modelStatus.metrics.training_seconds, 1)}s` : "-"}
                    </div>
                  </div>
                </div>

                {modelStatus?.trained && (
                  <>
                    <div className="flex items-center justify-between text-xs mb-1.5">
                      <span className="text-slate-400">Calidad predictiva</span>
                      <span className="font-bold tabular-nums text-violet-300">{formatNumber(modelQual, 0)}%</span>
                    </div>
                    <div className="h-2 w-full overflow-hidden rounded-full bg-white/[0.04] mb-2">
                      <div className="h-full rounded-full bg-gradient-to-r from-violet-500 to-purple-400 transition-all duration-700"
                        style={{ width: `${modelQual}%` }} />
                    </div>
                    <div className="text-[10px] text-slate-500">
                      {modelStatus.metrics.n_factors} factores · {modelStatus.metrics.epochs} epocas · {formatNumber(modelStatus.metrics.train_size)} train / {formatNumber(modelStatus.metrics.test_size)} test
                    </div>
                  </>
                )}

                {trainError && <Alert variant="destructive" className="border-red-400/10 bg-red-950/20 mt-3"><AlertTitle className="text-xs">Error</AlertTitle><AlertDescription className="text-[10px]">{trainError}</AlertDescription></Alert>}

                <Button onClick={handleTrain} disabled={trainLoading} className="w-full mt-4 bg-violet-500 hover:bg-violet-400 text-white font-bold">
                  {trainLoading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
                  {trainLoading ? "Entrenando..." : modelStatus?.trained ? "Reentrenar" : "Entrenar Modelo"}
                </Button>
              </div>
            </div>
          </section>

          {/* ==================== MEMORY METHODS ==================== */}
          <section ref={el => { sectionRefs.current["memory-user"] = el; }} data-s="memory-user" className="relative">
            <Orb className="left-[-20%] top-[10%] h-[350px] w-[350px] bg-cyan-400/10" />
            <Orb className="right-[-15%] bottom-[10%] h-[280px] w-[280px] bg-amber-400/8" />

            <h2 className="relative z-10 mb-5 text-2xl font-extrabold tracking-tight text-white">
              Recomendacion Basada en <span className="text-glow-cyan">Memoria</span>
            </h2>
            <p className="relative z-10 -mt-3 mb-6 text-sm text-slate-400">
              Dos enfoques complementarios que trabajan directamente sobre la matriz usuario-pelicula sin fase de entrenamiento.
            </p>

            <div className="relative z-10 grid gap-6 xl:grid-cols-2">
              {/* User-User column */}
              <div className="space-y-4">
                {/* Ratings */}
                <div className="glass p-5">
                  <h4 className="mb-3 flex items-center gap-2 text-sm font-bold text-white">
                    <Star className="h-4 w-4 text-amber-400" />
                    Peliculas calificadas por Usuario {selUser ?? "?"}
                  </h4>
                  {userLoading ? <SkeletonRow cols={1} /> : ratings.length === 0 ? (
                    <div className="rounded-xl border border-dashed border-white/10 p-6 text-center text-sm text-slate-500">Sin ratings para este usuario.</div>
                  ) : (
                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead className="text-[10px] font-semibold uppercase tracking-widest text-slate-500">Pelicula</TableHead>
                          <TableHead className="hidden text-[10px] font-semibold uppercase tracking-widest text-slate-500 md:table-cell">Generos</TableHead>
                          <TableHead className="text-right text-[10px] font-semibold uppercase tracking-widest text-slate-500">Rating</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {ratings.map(r => (
                          <TableRow key={r.movie_id} className="row-glass">
                            <TableCell className="text-sm font-medium text-white">{r.title}</TableCell>
                            <TableCell className="hidden md:table-cell"><GenreBadges genres={r.genres} limit={2} /></TableCell>
                            <TableCell className="text-right text-sm font-bold tabular-nums text-amber-200">{formatScore(r.rating)}</TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  )}
                </div>

                {/* Neighbors */}
                <div className="glass p-5">
                  <h4 className="mb-3 flex items-center gap-2 text-sm font-bold text-white">
                    <Network className="h-4 w-4 text-cyan-400" />
                    Vecinos similares (usuario-usuario)
                  </h4>
                  {userLoading ? <SkeletonRow cols={1} /> : !memUU || memUU.neighbors.length === 0 ? (
                    <div className="rounded-xl border border-dashed border-white/10 p-6 text-center text-sm text-slate-500">No se encontraron vecinos con suficientes peliculas en comun.</div>
                  ) : (
                    <div className="space-y-2">
                      {memUU.neighbors.slice(0, 8).map(n => (
                        <div key={n.user_id} className="flex items-center justify-between gap-3 rounded-xl border border-white/5 bg-white/[0.015] p-3">
                          <div>
                            <div className="text-sm font-semibold text-white">Usuario {n.user_id}</div>
                            <div className="text-[10px] text-slate-500">{n.overlap} en comun · {n.ratings_count} ratings · avg {formatScore(n.average_rating)}</div>
                          </div>
                          <Badge className="bg-cyan-500/10 text-cyan-300 border-cyan-500/20 text-xs">{formatScore(n.similarity)}</Badge>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>

              {/* User-User Recs */}
              <RecTable
                icon={Network} title="Recomendaciones Usuario-Usuario"
                desc="Predicciones ponderadas por los vecinos con gustos mas similares al usuario objetivo."
                items={memUU?.recommendations ?? []} loading={userLoading}
                scoreLabel="Estimado" accentBadge="cyan" emptyText="Selecciona un usuario con suficientes ratings para ver recomendaciones."
              />
            </div>

            {/* Item-Item section */}
            <div ref={el => { sectionRefs.current["memory-item"] = el; }} data-s="memory-item" className="relative z-10 mt-10">
              <h3 className="mb-5 text-xl font-extrabold tracking-tight text-white">
                Enfoque <span className="text-glow-amber">Item-Item</span>
              </h3>
              <p className="-mt-3 mb-6 text-sm text-slate-400">
                Busca peliculas similares a las que el usuario ya califico positivamente y las pondera por similitud.
              </p>

              <div className="grid gap-6 xl:grid-cols-2">
                {/* Seeds */}
                <div className="glass p-5">
                  <h4 className="mb-3 flex items-center gap-2 text-sm font-bold text-white">
                    <Film className="h-4 w-4 text-amber-400" />
                    Peliculas semilla
                  </h4>
                  {userLoading ? <SkeletonRow cols={1} /> : !memII || memII.seed_movies.length === 0 ? (
                    <div className="rounded-xl border border-dashed border-white/10 p-6 text-center text-sm text-slate-500">No hay peliculas con rating suficiente para este usuario.</div>
                  ) : (
                    <div className="space-y-2">
                      {memII.seed_movies.slice(0, 8).map(m => (
                        <div key={m.movie_id} className="flex items-center justify-between gap-3 rounded-xl border border-white/5 bg-white/[0.015] p-3">
                          <div>
                            <div className="text-sm font-semibold text-white">{m.title}</div>
                            <div className="mt-1.5"><GenreBadges genres={m.genres} limit={2} /></div>
                          </div>
                          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-amber-500/10 ring-1 ring-amber-500/20">
                            <span className="text-sm font-bold tabular-nums text-amber-300">{formatScore(m.rating)}</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>

                {/* Item-Item Recs */}
                <RecTable
                  icon={Film} title="Recomendaciones Item-Item"
                  desc="Peliculas similares a las favoritas del usuario ponderadas por su rating real."
                  items={memII?.recommendations ?? []} loading={userLoading}
                  scoreLabel="Score" accentBadge="amber" emptyText="Selecciona un usuario con ratings altos para generar recomendaciones."
                />
              </div>
            </div>
          </section>

          {/* ==================== MODEL ==================== */}
          <section ref={el => { sectionRefs.current.model = el; }} data-s="model" className="relative">
            <Orb className="right-[-25%] top-[20%] h-[400px] w-[400px] bg-violet-500/12" />

            <h2 className="relative z-10 mb-5 text-2xl font-extrabold tracking-tight text-white">
              Recomendacion Basada en <span className="text-glow-purple">Modelo</span>
            </h2>
            <p className="relative z-10 -mt-3 mb-6 text-sm text-slate-400">
              Factorizacion matricial: cada usuario y pelicula se representan como vectores en un espacio latente. El modelo aprende factores ocultos que explican las preferencias.
            </p>

            <div className="relative z-10">
              {!modelStatus?.trained ? (
                <div className="glass p-10 text-center">
                  <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-2xl bg-violet-500/10 ring-1 ring-violet-500/20 mb-4">
                    <BrainCircuit className="h-8 w-8 text-violet-400" />
                  </div>
                  <h3 className="text-lg font-bold text-white">Modelo no entrenado</h3>
                  <p className="mt-2 text-sm text-slate-400 max-w-md mx-auto">
                    Ve al Panel de Control y presiona &quot;Entrenar Modelo&quot; para habilitar predicciones basadas en factores latentes.
                  </p>
                </div>
              ) : (
                <RecTable
                  icon={BrainCircuit} title="Predicciones del Modelo"
                  desc={`Ratings estimados: media global + sesgo de usuario + sesgo de pelicula + factores latentes. RMSE: ${formatScore(modelStatus?.metrics?.rmse)} | MAE: ${formatScore(modelStatus?.metrics?.mae)}`}
                  items={modelRecs?.recommendations ?? []} loading={modelLoading}
                  scoreLabel="Predicho" accentBadge="violet" emptyText="El modelo no encontro peliculas para recomendar a este usuario."
                />
              )}
            </div>
          </section>

          {/* ==================== SIMILARITY ==================== */}
          <section ref={el => { sectionRefs.current.similarity = el; }} data-s="similarity" className="relative">
            <Orb className="left-[-15%] bottom-[-10%] h-[300px] w-[300px] bg-cyan-400/10" />

            <h2 className="relative z-10 mb-5 text-2xl font-extrabold tracking-tight text-white">
              Busqueda de <span className="text-glow-cyan">Peliculas Similares</span>
            </h2>
            <p className="relative z-10 -mt-3 mb-6 text-sm text-slate-400">
              Demostracion directa del enfoque item-item: busca cualquier pelicula del catalogo y descubre cuales son mas parecidas.
            </p>

            <div className="relative z-10 grid gap-6 xl:grid-cols-2">
              {/* Search */}
              <div className="glass p-5">
                <h4 className="mb-3 flex items-center gap-2 text-sm font-bold text-white">
                  <Search className="h-4 w-4 text-cyan-400" />
                  Buscar pelicula
                </h4>
                <Input
                  value={searchQ} onChange={e => setSearchQ(e.target.value)}
                  placeholder="Toy Story, Matrix, Batman..."
                  className="bg-white/[0.02] border-white/10 text-white placeholder:text-slate-600 mb-3"
                />
                {searchLoading ? <SkeletonRow cols={1} /> : movies.length === 0 && searchQ.trim().length >= 2 ? (
                  <div className="rounded-xl border border-dashed border-white/10 p-6 text-center text-sm text-slate-500">Sin resultados para &quot;{searchQ}&quot;.</div>
                ) : (
                  <div className="space-y-2 max-h-[420px] overflow-y-auto pr-1">
                    {movies.map(m => (
                      <button key={m.movie_id} onClick={() => handleSimilar(m.movie_id)}
                        className="w-full rounded-xl border border-white/5 bg-white/[0.01] p-3 text-left transition hover:border-cyan-400/20 hover:bg-cyan-400/[0.03]">
                        <div className="flex items-start justify-between gap-3">
                          <div>
                            <div className="text-sm font-semibold text-white">{m.title}</div>
                            <div className="mt-1.5"><GenreBadges genres={m.genres} limit={3} /></div>
                          </div>
                          <Badge variant="outline" className="shrink-0 border-white/10 text-[10px] text-slate-500">{formatNumber(m.rating_count)} ratings</Badge>
                        </div>
                        <div className="mt-1 text-[10px] text-slate-600">Promedio: {formatScore(m.average_rating)}</div>
                      </button>
                    ))}
                  </div>
                )}
              </div>

              {/* Similar results */}
              <RecTable
                icon={Search} title={similar?.movie ? `Similares a ${similar.movie.title}` : "Peliculas similares"}
                desc="Similitud coseno ajustada entre items basada en ratings compartidos del dataset real."
                items={similar?.similar_movies ?? []} loading={simLoading}
                scoreLabel="Similitud" accentBadge="cyan" emptyText="Busca y selecciona una pelicula para ver sus similares por item-item."
              />
            </div>
          </section>

          {/* ==================== COMPARISON ==================== */}
          <section ref={el => { sectionRefs.current.comparison = el; }} data-s="comparison" className="relative">
            <Orb className="right-[-20%] top-[-10%] h-[350px] w-[350px] bg-violet-500/10" />

            <h2 className="relative z-10 mb-5 text-2xl font-extrabold tracking-tight text-white">
              <span className="text-glow-purple">Comparacion</span> de Enfoques
            </h2>
            <p className="relative z-10 -mt-3 mb-6 text-sm text-slate-400">
              Comparativa directa de los resultados que cada metodo produce para el mismo usuario.
            </p>

            {!modelStatus?.trained && (
              <Alert className="relative z-10 mb-5 border-amber-400/15 bg-amber-400/[0.04] backdrop-blur text-amber-200/80">
                <AlertCircle className="h-4 w-4" />
                <AlertTitle className="text-sm font-semibold">Modelo sin entrenar</AlertTitle>
                <AlertDescription className="text-xs">Entrena el modelo para incluir la factorizacion matricial en la comparativa.</AlertDescription>
              </Alert>
            )}

            <div className="relative z-10 grid gap-6 xl:grid-cols-3">
              {/* User-User column */}
              <div className="glass p-5">
                <div className="mb-4 flex items-center gap-2">
                  <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-cyan-500/10 ring-1 ring-cyan-500/20">
                    <Network className="h-4 w-4 text-cyan-400" />
                  </div>
                  <div>
                    <h4 className="text-sm font-bold text-white">Usuario-Usuario</h4>
                    <Badge className="bg-cyan-500/10 text-cyan-300 border-cyan-500/20 text-[10px]">Memoria</Badge>
                  </div>
                </div>
                <p className="text-xs text-slate-400 mb-3">Encuentra vecinos con gustos similares y pondera sus calificaciones.</p>
                {userLoading ? <SkeletonRow cols={1} /> : memUU?.recommendations.slice(0, 4).map(r => (
                  <MiniRecRow key={r.movie_id} item={r} accent="bg-cyan-500/10 text-cyan-200" />
                )) || <div className="text-xs text-slate-500 text-center py-6">Sin datos</div>}
              </div>

              {/* Item-Item column */}
              <div className="glass p-5">
                <div className="mb-4 flex items-center gap-2">
                  <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-amber-500/10 ring-1 ring-amber-500/20">
                    <Film className="h-4 w-4 text-amber-400" />
                  </div>
                  <div>
                    <h4 className="text-sm font-bold text-white">Item-Item</h4>
                    <Badge className="bg-amber-500/10 text-amber-300 border-amber-500/20 text-[10px]">Memoria</Badge>
                  </div>
                </div>
                <p className="text-xs text-slate-400 mb-3">Busca peliculas parecidas a las favoritas del usuario.</p>
                {userLoading ? <SkeletonRow cols={1} /> : memII?.recommendations.slice(0, 4).map(r => (
                  <MiniRecRow key={r.movie_id} item={r} accent="bg-amber-500/10 text-amber-200" />
                )) || <div className="text-xs text-slate-500 text-center py-6">Sin datos</div>}
              </div>

              {/* Model column */}
              <div className="glass p-5">
                <div className="mb-4 flex items-center gap-2">
                  <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-violet-500/10 ring-1 ring-violet-500/20">
                    <BrainCircuit className="h-4 w-4 text-violet-400" />
                  </div>
                  <div>
                    <h4 className="text-sm font-bold text-white">Factorizacion Matricial</h4>
                    <Badge className="bg-violet-500/10 text-violet-300 border-violet-500/20 text-[10px]">Modelo</Badge>
                  </div>
                </div>
                <p className="text-xs text-slate-400 mb-3">Aprende factores latentes y predice ratings no observados.</p>
                {!modelStatus?.trained ? (
                  <div className="rounded-xl border border-dashed border-white/10 p-6 text-center text-xs text-slate-500">Entrena el modelo para ver resultados.</div>
                ) : modelLoading ? <SkeletonRow cols={1} /> : modelRecs?.recommendations.slice(0, 4).map(r => (
                  <MiniRecRow key={r.movie_id} item={r} accent="bg-violet-500/10 text-violet-200" />
                )) || <div className="text-xs text-slate-500 text-center py-6">Sin datos</div>}
              </div>
            </div>
          </section>

          {/* ==================== FOOTER ==================== */}
          <footer className="rounded-2xl border border-white/5 bg-white/[0.01] p-5 text-sm backdrop-blur">
            <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
              <div className="flex items-center gap-2 text-slate-400 text-xs">
                <Sparkles className="h-4 w-4 text-violet-400" />
                Implementacion completa: memoria usuario-usuario, item-item y factorizacion matricial.
              </div>
              <div className="flex items-center gap-4 text-slate-600 text-[11px]">
                <span>MovieLens real</span><span>·</span><span>Next.js</span><span>·</span><span>shadcn/ui</span><span>·</span><span>FastAPI</span>
              </div>
            </div>
          </footer>
        </div>
      </main>
    </div>
  );
}
