import { Star } from "lucide-react";

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import type { RatingInfo } from "@/lib/types";
import { formatScore } from "@/lib/utils";

import { GenreBadges } from "./recommendation-card";

type UserRatingsPanelProps = {
  ratings: RatingInfo[];
  loading: boolean;
};

export function UserRatingsPanel({ ratings, loading }: UserRatingsPanelProps) {
  return (
    <Card className="glass-panel border-slate-800/80">
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-xl">
          <Star className="h-5 w-5 text-amber-300" />
          Peliculas calificadas
        </CardTitle>
        <CardDescription>Ratings reales del usuario seleccionado, ordenados por preferencia.</CardDescription>
      </CardHeader>
      <CardContent>
        {loading ? (
          <div className="space-y-3">
            {Array.from({ length: 5 }).map((_, index) => (
              <Skeleton key={index} className="h-12 bg-slate-800" />
            ))}
          </div>
        ) : (
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Pelicula</TableHead>
                <TableHead className="hidden md:table-cell">Generos</TableHead>
                <TableHead className="text-right">Rating</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {ratings.map((rating) => (
                <TableRow key={rating.movie_id}>
                  <TableCell className="font-medium text-slate-100">{rating.title}</TableCell>
                  <TableCell className="hidden md:table-cell">
                    <GenreBadges genres={rating.genres} limit={2} />
                  </TableCell>
                  <TableCell className="text-right font-semibold text-amber-200">{formatScore(rating.rating)}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        )}
      </CardContent>
    </Card>
  );
}
