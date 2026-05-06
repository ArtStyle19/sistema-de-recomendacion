import { GitCompareArrows } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import type { MemoryItemItemResponse, MemoryUserUserResponse, ModelRecommendationResponse } from "@/lib/types";
import { formatScore } from "@/lib/utils";

type ComparisonPanelProps = {
  userUser: MemoryUserUserResponse | null;
  itemItem: MemoryItemItemResponse | null;
  model: ModelRecommendationResponse | null;
};

export function ComparisonPanel({ userUser, itemItem, model }: ComparisonPanelProps) {
  const rows = [
    {
      method: "Usuario-Usuario",
      type: "Memoria",
      strength: "Explica recomendaciones por vecinos similares.",
      count: userUser?.recommendations.length ?? 0,
      top: userUser?.recommendations[0]
    },
    {
      method: "Item-Item",
      type: "Memoria",
      strength: "Usa peliculas favoritas como semillas y busca items parecidos.",
      count: itemItem?.recommendations.length ?? 0,
      top: itemItem?.recommendations[0]
    },
    {
      method: "Factorizacion Matricial",
      type: "Modelo",
      strength: "Aprende factores latentes y predice ratings no observados.",
      count: model?.recommendations.length ?? 0,
      top: model?.recommendations[0]
    }
  ];

  return (
    <Card className="glass-panel border-slate-800/80">
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-xl">
          <GitCompareArrows className="h-5 w-5 text-emerald-300" />
          Comparacion de enfoques
        </CardTitle>
        <CardDescription>Resumen operativo de los tres metodos implementados para el usuario seleccionado.</CardDescription>
      </CardHeader>
      <CardContent>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Metodo</TableHead>
              <TableHead>Tipo</TableHead>
              <TableHead>Fortaleza</TableHead>
              <TableHead className="text-right">Top score</TableHead>
              <TableHead className="hidden lg:table-cell">Mejor recomendacion</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {rows.map((row) => (
              <TableRow key={row.method}>
                <TableCell className="font-semibold text-slate-100">{row.method}</TableCell>
                <TableCell>
                  <Badge className={row.type === "Modelo" ? "bg-fuchsia-300 text-slate-950" : "bg-cyan-300 text-slate-950"}>
                    {row.type}
                  </Badge>
                </TableCell>
                <TableCell className="max-w-md text-muted-foreground">{row.strength}</TableCell>
                <TableCell className="text-right font-semibold text-cyan-200">{formatScore(row.top?.score)}</TableCell>
                <TableCell className="hidden lg:table-cell">
                  {row.top ? (
                    <span className="text-slate-100">{row.top.title}</span>
                  ) : (
                    <span className="text-muted-foreground">Sin datos</span>
                  )}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </CardContent>
    </Card>
  );
}
