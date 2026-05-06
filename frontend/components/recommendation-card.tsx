import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import type { RecommendationInfo } from "@/lib/types";
import { cn, formatNumber, formatScore } from "@/lib/utils";

type RecommendationCardProps = {
  title: string;
  description: string;
  recommendations: RecommendationInfo[];
  loading?: boolean;
  scoreLabel?: string;
  className?: string;
};

export function GenreBadges({ genres, limit = 3 }: { genres: string[]; limit?: number }) {
  const visible = genres.slice(0, limit);
  const remaining = genres.length - visible.length;
  if (genres.length === 0) {
    return <Badge variant="outline" className="border-slate-700 text-slate-400">Sin genero</Badge>;
  }
  return (
    <div className="flex flex-wrap gap-1.5">
      {visible.map((genre) => (
        <Badge key={genre} variant="secondary" className="bg-slate-800/80 text-slate-200">
          {genre}
        </Badge>
      ))}
      {remaining > 0 ? <Badge variant="outline">+{remaining}</Badge> : null}
    </div>
  );
}

export function RecommendationCard({
  title,
  description,
  recommendations,
  loading,
  scoreLabel = "Score",
  className
}: RecommendationCardProps) {
  return (
    <Card className={cn("glass-panel border-slate-800/80", className)}>
      <CardHeader>
        <CardTitle className="text-xl">{title}</CardTitle>
        <CardDescription>{description}</CardDescription>
      </CardHeader>
      <CardContent>
        {loading ? (
          <div className="space-y-3">
            {Array.from({ length: 5 }).map((_, index) => (
              <Skeleton key={index} className="h-14 w-full bg-slate-800" />
            ))}
          </div>
        ) : recommendations.length === 0 ? (
          <div className="rounded-lg border border-dashed border-slate-700 p-6 text-sm text-muted-foreground">
            No hay resultados para mostrar todavia.
          </div>
        ) : (
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Pelicula</TableHead>
                <TableHead>Generos</TableHead>
                <TableHead className="text-right">{scoreLabel}</TableHead>
                <TableHead className="hidden text-right lg:table-cell">Soporte</TableHead>
                <TableHead className="hidden text-right xl:table-cell">Promedio</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {recommendations.map((item) => (
                <TableRow key={`${title}-${item.movie_id}`}>
                  <TableCell>
                    <div className="font-medium text-slate-100">{item.title}</div>
                    <div className="mt-1 text-xs text-muted-foreground">{item.explanation}</div>
                  </TableCell>
                  <TableCell>
                    <GenreBadges genres={item.genres} />
                  </TableCell>
                  <TableCell className="text-right font-semibold text-cyan-200">{formatScore(item.score)}</TableCell>
                  <TableCell className="hidden text-right text-muted-foreground lg:table-cell">
                    {formatNumber(item.support)}
                  </TableCell>
                  <TableCell className="hidden text-right text-muted-foreground xl:table-cell">
                    {formatScore(item.average_rating)}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        )}
      </CardContent>
    </Card>
  );
}
