import { useState } from "react";
import { Link } from "react-router-dom";
import { useSelectedProfileId } from "@/hooks/useProfile";
import { useRecommend } from "@/hooks/useRecommend";
import { useFeedback } from "@/hooks/useFeedback";
import { useDebouncedValue } from "@/hooks/useDebouncedValue";
import { Alert, AlertTitle, AlertDescription } from "@/components/ui/alert";
import { useToast } from "@/hooks/use-toast";
import MovieCard from "@/components/MovieCard";
import WeightSliders, { DEFAULT_WEIGHTS } from "@/components/WeightSliders";
import type { Weights } from "@/lib/types";

export default function Recommend() {
  const { id: userId } = useSelectedProfileId();
  const [k, setK] = useState(5);
  const [weights, setWeights] = useState<Weights>(DEFAULT_WEIGHTS);
  const debouncedWeights = useDebouncedValue(weights, 300);
  const { toast } = useToast();

  const { data, isLoading, isError, error, isFetching } = useRecommend(
    { user_id: userId ?? "", k, weights: debouncedWeights },
    !!userId,
  );

  const feedback = useFeedback();

  function rate(movieId: string, rating: number) {
    if (!userId) return;
    const movie = data?.items.find((it) => it.movie_id === movieId);
    feedback.mutate(
      { user_id: userId, movie_id: movieId, rating, movie_title: movie?.title },
      {
        onSuccess: () => toast({ title: "Feedback registrado", description: `${movie?.title ?? movieId} → ${rating}★` }),
        onError: (e: Error) => toast({ title: "Error", description: e.message, variant: "destructive" }),
      },
    );
  }

  if (!userId) {
    return (
      <Alert>
        <AlertTitle>Selecciona un perfil primero</AlertTitle>
        <AlertDescription>
          Ve a <Link to="/" className="underline">Home</Link> y elige uno de los perfiles preconfigurados.
        </AlertDescription>
      </Alert>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Recomendaciones</h1>
        <p className="text-muted-foreground">Las mejores k películas para tu perfil.</p>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1fr_320px]">
        <div className="space-y-4">
          <div className="flex items-center gap-3">
            <label className="text-sm font-medium">k =</label>
            <input
              type="number" min={1} max={50} value={k}
              onChange={(e) => setK(Math.min(50, Math.max(1, parseInt(e.target.value) || 1)))}
              className="w-20 rounded-md border px-2 py-1 text-sm"
            />
            {data && (
              <span className="text-xs text-muted-foreground">
                · {data.state_snapshot.candidates_after_filter} candidatas · {data.state_snapshot.latency_ms.toFixed(0)}ms
                {isFetching && " · actualizando…"}
              </span>
            )}
          </div>

          {isLoading && (
            <div className="grid gap-4 md:grid-cols-2">
              {[1, 2, 3, 4].map((i) => (
                <div key={i} className="h-40 animate-pulse rounded-lg bg-muted" />
              ))}
            </div>
          )}

          {isError && (
            <Alert variant="destructive">
              <AlertTitle>Error al recomendar</AlertTitle>
              <AlertDescription>{(error as Error).message}</AlertDescription>
            </Alert>
          )}

          {data && data.items.length === 0 && (
            <Alert>
              <AlertTitle>Sin resultados</AlertTitle>
              <AlertDescription>
                Ninguna película pasó tus filtros. Probá relajando preferencias en Perfil.
              </AlertDescription>
            </Alert>
          )}

          {data && (
            <div className="grid gap-4 md:grid-cols-2">
              {data.items.map((item, i) => (
                <MovieCard
                  key={item.movie_id}
                  item={item}
                  rank={i + 1}
                  onRate={(r) => rate(item.movie_id, r)}
                />
              ))}
            </div>
          )}
        </div>

        <aside className="space-y-4">
          <WeightSliders value={weights} onChange={setWeights} />
        </aside>
      </div>
    </div>
  );
}
