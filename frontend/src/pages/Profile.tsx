import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useMutation, useQueryClient, useQuery } from "@tanstack/react-query";
import { Plus, X } from "lucide-react";
import { useSelectedProfileId, useProfile } from "@/hooks/useProfile";
import { useLocalHistory } from "@/hooks/useFeedback";
import { api } from "@/lib/api";
import type { ProfileUpdate } from "@/lib/types";
import { Alert, AlertTitle, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { useToast } from "@/hooks/use-toast";
import { cn } from "@/lib/utils";

type Tab = "preferences" | "history";

export default function Profile() {
  const { id } = useSelectedProfileId();
  const { data: profile, isLoading, isError, error } = useProfile(id);
  const { toast } = useToast();
  const qc = useQueryClient();
  const history = useLocalHistory(id);

  const [tab, setTab] = useState<Tab>("preferences");
  const [draft, setDraft] = useState<ProfileUpdate>({});
  const [customGenre, setCustomGenre] = useState("");

  const genreCatalog = useQuery({
    queryKey: ["catalog-stats"],
    queryFn: () => api.catalogStats(),
    staleTime: 60_000,
  });

  useEffect(() => {
    if (profile) {
      setDraft({
        favorite_genres: [...profile.favorite_genres],
        language: profile.language,
        year_min: profile.year_min,
        year_max: profile.year_max,
      });
    }
  }, [profile]);

  const update = useMutation({
    mutationFn: () => api.updateProfile(id!, draft),
    onSuccess: () => {
      toast({ title: "Perfil actualizado" });
      qc.invalidateQueries({ queryKey: ["profile", id] });
      qc.invalidateQueries({ queryKey: ["recommend"] });
    },
    onError: (e: Error) => toast({ title: "Error", description: e.message, variant: "destructive" }),
  });

  if (!id) {
    return (
      <Alert>
        <AlertTitle>Selecciona un perfil primero</AlertTitle>
        <AlertDescription>
          Andá a <Link to="/" className="underline">Inicio</Link>.
        </AlertDescription>
      </Alert>
    );
  }

  if (isLoading) return <p className="text-muted-foreground">Cargando perfil…</p>;
  if (isError) {
    return (
      <Alert variant="destructive">
        <AlertTitle>Error</AlertTitle>
        <AlertDescription>{(error as Error).message}</AlertDescription>
      </Alert>
    );
  }
  if (!profile) return null;

  const selectedGenres = draft.favorite_genres ?? [];

  function toggleGenre(genre: string) {
    const set = new Set(selectedGenres);
    if (set.has(genre)) set.delete(genre);
    else set.add(genre);
    setDraft({ ...draft, favorite_genres: Array.from(set) });
  }

  function addCustomGenre() {
    const g = customGenre.trim();
    if (!g || selectedGenres.includes(g)) {
      setCustomGenre("");
      return;
    }
    setDraft({ ...draft, favorite_genres: [...selectedGenres, g] });
    setCustomGenre("");
  }

  return (
    <div className="space-y-6 max-w-2xl">
      <div>
        <h1 className="text-2xl font-bold">{profile.name}</h1>
        <p className="text-muted-foreground">{profile.description}</p>
      </div>

      <div className="border-b">
        <div className="flex gap-1">
          <TabButton active={tab === "preferences"} onClick={() => setTab("preferences")}>
            Preferencias
          </TabButton>
          <TabButton active={tab === "history"} onClick={() => setTab("history")}>
            Historial
            {history.length > 0 && (
              <Badge variant="secondary" className="ml-2">{history.length}</Badge>
            )}
          </TabButton>
        </div>
      </div>

      {tab === "preferences" && (
        <div className="space-y-4 rounded-lg border p-4">
          <div className="space-y-3">
            <Label>Géneros favoritos</Label>

            {selectedGenres.length > 0 ? (
              <div className="flex flex-wrap gap-1.5">
                {selectedGenres.map((g) => (
                  <button
                    key={g}
                    type="button"
                    onClick={() => toggleGenre(g)}
                    className="group inline-flex items-center gap-1 rounded-full bg-primary text-primary-foreground px-3 py-1 text-xs font-medium transition-opacity hover:opacity-80"
                    title="Quitar"
                  >
                    {g}
                    <X className="h-3 w-3 opacity-60 group-hover:opacity-100" />
                  </button>
                ))}
              </div>
            ) : (
              <p className="text-xs text-muted-foreground">Todavía no elegiste ninguno.</p>
            )}

            <div className="space-y-2">
              <p className="text-xs text-muted-foreground">Tocá para agregar:</p>
              <div className="flex flex-wrap gap-1.5">
                {(genreCatalog.data?.by_genre ?? []).map(({ genre }) => {
                  const selected = selectedGenres.includes(genre);
                  return (
                    <button
                      key={genre}
                      type="button"
                      onClick={() => toggleGenre(genre)}
                      className={cn(
                        "rounded-full px-3 py-1 text-xs font-medium border transition-colors",
                        selected
                          ? "bg-primary text-primary-foreground border-primary"
                          : "bg-background hover:bg-accent text-foreground border-border",
                      )}
                    >
                      {genre}
                    </button>
                  );
                })}
                {genreCatalog.isLoading && (
                  <span className="text-xs text-muted-foreground">Cargando…</span>
                )}
              </div>
            </div>

            <div className="flex gap-2 pt-1">
              <Input
                value={customGenre}
                onChange={(e) => setCustomGenre(e.target.value)}
                onKeyDown={(e) => { if (e.key === "Enter") { e.preventDefault(); addCustomGenre(); } }}
                placeholder="Otro género…"
                className="h-9"
              />
              <Button
                type="button"
                size="sm"
                variant="outline"
                onClick={addCustomGenre}
                disabled={!customGenre.trim()}
              >
                <Plus className="h-4 w-4 mr-1" /> Agregar
              </Button>
            </div>
          </div>

          <div className="space-y-2">
            <Label>Idioma</Label>
            <Input
              value={draft.language ?? ""}
              onChange={(e) => setDraft({ ...draft, language: e.target.value })}
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div className="space-y-2">
              <Label>Año mínimo</Label>
              <Input
                type="number"
                value={draft.year_min ?? ""}
                onChange={(e) => setDraft({ ...draft, year_min: parseInt(e.target.value) || 0 })}
              />
            </div>
            <div className="space-y-2">
              <Label>Año máximo</Label>
              <Input
                type="number"
                value={draft.year_max ?? ""}
                onChange={(e) => setDraft({ ...draft, year_max: parseInt(e.target.value) || 0 })}
              />
            </div>
          </div>

          <Button onClick={() => update.mutate()} disabled={update.isPending}>
            {update.isPending ? "Guardando…" : "Guardar preferencias"}
          </Button>
        </div>
      )}

      {tab === "history" && (
        <div className="space-y-3">
          <p className="text-sm text-muted-foreground">
            Películas que calificaste en esta sesión.
          </p>
          {history.length === 0 ? (
            <Alert>
              <AlertTitle>Todavía no calificaste nada</AlertTitle>
              <AlertDescription>
                Andá a <Link to="/recommend" className="underline">Recomendaciones</Link> y
                calificá una película con estrellas.
              </AlertDescription>
            </Alert>
          ) : (
            <div className="space-y-2">
              {history.map((item, i) => (
                <Card key={`${item.timestamp}-${i}`}>
                  <CardContent className="flex items-center justify-between p-4">
                    <div>
                      <p className="font-medium">{item.movie_title}</p>
                      <p className="text-xs text-muted-foreground">
                        {new Date(item.timestamp).toLocaleString()}
                      </p>
                    </div>
                    <Badge variant="secondary">{"★".repeat(Math.round(item.rating))}</Badge>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

function TabButton({
  active, onClick, children,
}: {
  active: boolean;
  onClick: () => void;
  children: React.ReactNode;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={cn(
        "relative px-4 py-2 text-sm font-medium transition-colors",
        active
          ? "text-foreground"
          : "text-muted-foreground hover:text-foreground",
      )}
    >
      {children}
      {active && (
        <span className="absolute inset-x-0 -bottom-px h-0.5 bg-primary" />
      )}
    </button>
  );
}
