import { useState } from "react";
import { Link } from "react-router-dom";
import { useMutation } from "@tanstack/react-query";
import { useSelectedProfileId } from "@/hooks/useProfile";
import { api } from "@/lib/api";
import type { RefineOut } from "@/lib/types";
import { Alert, AlertTitle, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import MovieCard from "@/components/MovieCard";

export default function Refine() {
  const { id: userId } = useSelectedProfileId();
  const [query, setQuery] = useState("");
  const [k, setK] = useState(5);

  const refine = useMutation({
    mutationFn: (): Promise<RefineOut> =>
      api.refine({ user_id: userId!, k, query }),
  });

  if (!userId) {
    return (
      <Alert>
        <AlertTitle>Selecciona un perfil primero</AlertTitle>
        <AlertDescription>
          Ve a <Link to="/" className="underline">Home</Link>.
        </AlertDescription>
      </Alert>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Buscar por descripción</h1>
        <p className="text-muted-foreground">
          Describí qué querés ver. Busca en todo el catálogo, sin filtros por perfil.
        </p>
      </div>

      <div className="flex gap-2">
        <Input
          placeholder="Ej. películas con viajes en el tiempo"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={(e) => { if (e.key === "Enter" && query.trim()) refine.mutate(); }}
        />
        <Input
          type="number" min={1} max={50} value={k}
          onChange={(e) => setK(Math.min(50, Math.max(1, parseInt(e.target.value) || 1)))}
          className="w-20"
        />
        <Button onClick={() => refine.mutate()} disabled={!query.trim() || refine.isPending}>
          {refine.isPending ? "Refinando…" : "Refinar"}
        </Button>
      </div>

      {refine.isError && (
        <Alert variant="destructive">
          <AlertTitle>Error</AlertTitle>
          <AlertDescription>{(refine.error as Error).message}</AlertDescription>
        </Alert>
      )}

      {refine.data && (
        <div className="space-y-2">
          <p className="text-sm text-muted-foreground">
            Buscaste: <code className="bg-muted px-1.5 py-0.5 rounded">{refine.data.query_used}</code>
          </p>
          <div className="grid gap-4 md:grid-cols-2">
            {refine.data.items.map((item, i) => (
              <MovieCard key={item.movie_id} item={item} rank={i + 1} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
