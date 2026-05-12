import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import {
  Bar, BarChart, CartesianGrid, Cell, Legend, Pie, PieChart,
  ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ChevronLeft, ChevronRight, Loader2 } from "lucide-react";

const PIE_COLORS = [
  "#6366f1", "#a855f7", "#ec4899", "#f43f5e", "#f97316",
  "#eab308", "#84cc16", "#10b981", "#06b6d4", "#3b82f6",
];

export default function Catalog() {
  const [page, setPage] = useState(1);
  const [pageSize] = useState(20);
  const [search, setSearch] = useState("");
  const [appliedSearch, setAppliedSearch] = useState("");

  const stats = useQuery({
    queryKey: ["catalog-stats"],
    queryFn: () => api.catalogStats(),
  });

  const movies = useQuery({
    queryKey: ["movies", page, pageSize, appliedSearch],
    queryFn: () => api.listMovies({ page, page_size: pageSize, q: appliedSearch || undefined }),
    placeholderData: (prev) => prev,
  });

  function doSearch() {
    setAppliedSearch(search.trim());
    setPage(1);
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold">Catálogo</h1>
        <p className="text-muted-foreground">
          Todo lo que tiene el recomendador, con un vistazo a cómo está distribuido.
        </p>
      </div>

      {stats.isLoading && (
        <div className="flex items-center gap-2 text-muted-foreground">
          <Loader2 className="h-4 w-4 animate-spin" /> Cargando estadísticas…
        </div>
      )}

      {stats.isError && (
        <Alert variant="destructive">
          <AlertTitle>Error al cargar estadísticas</AlertTitle>
          <AlertDescription>{(stats.error as Error).message}</AlertDescription>
        </Alert>
      )}

      {stats.data && (
        <>
          <div className="grid gap-4 grid-cols-2 lg:grid-cols-4">
            <HeadlineCard label="Películas" value={stats.data.total_movies.toLocaleString("es-AR")} />
            <HeadlineCard label="Géneros distintos" value={stats.data.total_genres.toString()} />
            <HeadlineCard label="Año más viejo" value={stats.data.year_min ? String(stats.data.year_min) : "—"} />
            <HeadlineCard label="Año más nuevo" value={stats.data.year_max ? String(stats.data.year_max) : "—"} />
          </div>

          <div className="grid gap-6 lg:grid-cols-2">
            <ChartCard title="Películas por género (top 20)">
              <ResponsiveContainer width="100%" height={420}>
                <BarChart
                  data={stats.data.by_genre}
                  layout="vertical"
                  margin={{ left: 20, right: 20, top: 8, bottom: 8 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                  <XAxis type="number" stroke="hsl(var(--muted-foreground))" fontSize={12} />
                  <YAxis
                    dataKey="genre"
                    type="category"
                    width={100}
                    stroke="hsl(var(--muted-foreground))"
                    fontSize={12}
                  />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "hsl(var(--card))",
                      border: "1px solid hsl(var(--border))",
                      borderRadius: 6,
                    }}
                  />
                  <Bar dataKey="count" fill="#6366f1" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </ChartCard>

            <ChartCard title="Películas por década">
              <ResponsiveContainer width="100%" height={420}>
                <BarChart
                  data={stats.data.by_decade.map((d) => ({ decade: `${d.decade}s`, count: d.count }))}
                  margin={{ left: 8, right: 20, top: 8, bottom: 8 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                  <XAxis dataKey="decade" stroke="hsl(var(--muted-foreground))" fontSize={12} />
                  <YAxis stroke="hsl(var(--muted-foreground))" fontSize={12} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "hsl(var(--card))",
                      border: "1px solid hsl(var(--border))",
                      borderRadius: 6,
                    }}
                  />
                  <Bar dataKey="count" fill="#a855f7" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </ChartCard>

            <ChartCard title="Idiomas">
              <ResponsiveContainer width="100%" height={420}>
                <PieChart>
                  <Pie
                    data={stats.data.by_language}
                    dataKey="count"
                    nameKey="language"
                    cx="50%"
                    cy="50%"
                    outerRadius={140}
                    // eslint-disable-next-line @typescript-eslint/no-explicit-any
                    label={(props: any) => {
                      const p = props.payload ?? props;
                      return `${p.language ?? ""} (${p.count ?? 0})`;
                    }}
                  >
                    {stats.data.by_language.map((_, i) => (
                      <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "hsl(var(--card))",
                      border: "1px solid hsl(var(--border))",
                      borderRadius: 6,
                    }}
                  />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            </ChartCard>

            <ChartCard title="Combinaciones de género más comunes">
              <ResponsiveContainer width="100%" height={420}>
                <BarChart
                  data={stats.data.top_genre_pairs}
                  layout="vertical"
                  margin={{ left: 20, right: 20, top: 8, bottom: 8 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                  <XAxis type="number" stroke="hsl(var(--muted-foreground))" fontSize={12} />
                  <YAxis
                    dataKey="pair"
                    type="category"
                    width={140}
                    stroke="hsl(var(--muted-foreground))"
                    fontSize={11}
                  />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "hsl(var(--card))",
                      border: "1px solid hsl(var(--border))",
                      borderRadius: 6,
                    }}
                  />
                  <Bar dataKey="count" fill="#ec4899" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </ChartCard>
          </div>
        </>
      )}

      <div className="space-y-4">
        <div className="flex items-center justify-between gap-3 flex-wrap">
          <h2 className="text-xl font-semibold">Listado</h2>
          <div className="flex gap-2">
            <Input
              placeholder="Buscar por título…"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              onKeyDown={(e) => { if (e.key === "Enter") doSearch(); }}
              className="w-[260px]"
            />
            <Button onClick={doSearch} size="sm">Buscar</Button>
            {appliedSearch && (
              <Button
                variant="ghost"
                size="sm"
                onClick={() => { setSearch(""); setAppliedSearch(""); setPage(1); }}
              >
                Limpiar
              </Button>
            )}
          </div>
        </div>

        {movies.isLoading && !movies.data && (
          <div className="flex items-center gap-2 text-muted-foreground">
            <Loader2 className="h-4 w-4 animate-spin" /> Cargando películas…
          </div>
        )}

        {movies.isError && (
          <Alert variant="destructive">
            <AlertTitle>Error al cargar películas</AlertTitle>
            <AlertDescription>{(movies.error as Error).message}</AlertDescription>
          </Alert>
        )}

        {movies.data && (
          <>
            <p className="text-sm text-muted-foreground">
              {movies.data.total.toLocaleString("es-AR")} resultados
              {appliedSearch && <> para "<b>{appliedSearch}</b>"</>}
              {" · "}página {movies.data.page} de {movies.data.total_pages}
            </p>

            <div className="rounded-lg border overflow-hidden">
              <table className="w-full text-sm">
                <thead className="bg-muted/50 text-left text-xs uppercase tracking-wide text-muted-foreground">
                  <tr>
                    <th className="px-3 py-2 font-medium">Título</th>
                    <th className="px-3 py-2 font-medium w-20">Año</th>
                    <th className="px-3 py-2 font-medium">Géneros</th>
                    <th className="px-3 py-2 font-medium w-24">Idioma</th>
                  </tr>
                </thead>
                <tbody>
                  {movies.data.items.map((m) => (
                    <tr key={m.id} className="border-t hover:bg-muted/30">
                      <td className="px-3 py-2 font-medium">{m.title}</td>
                      <td className="px-3 py-2 tabular-nums text-muted-foreground">{m.year || "—"}</td>
                      <td className="px-3 py-2">
                        <div className="flex flex-wrap gap-1">
                          {m.genres.map((g) => (
                            <Badge key={g} variant="secondary" className="text-xs">{g}</Badge>
                          ))}
                        </div>
                      </td>
                      <td className="px-3 py-2 text-muted-foreground">{m.language}</td>
                    </tr>
                  ))}
                  {movies.data.items.length === 0 && (
                    <tr>
                      <td colSpan={4} className="px-3 py-8 text-center text-muted-foreground">
                        No hay películas para esta búsqueda.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>

            <div className="flex items-center justify-between">
              <Button
                variant="outline"
                size="sm"
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                disabled={page === 1 || movies.isFetching}
              >
                <ChevronLeft className="h-4 w-4 mr-1" />
                Anterior
              </Button>
              <PageNumbers
                page={page}
                totalPages={movies.data.total_pages}
                onJump={(p) => setPage(p)}
              />
              <Button
                variant="outline"
                size="sm"
                onClick={() => setPage((p) => Math.min(movies.data!.total_pages, p + 1))}
                disabled={page >= movies.data.total_pages || movies.isFetching}
              >
                Siguiente
                <ChevronRight className="h-4 w-4 ml-1" />
              </Button>
            </div>
          </>
        )}
      </div>
    </div>
  );
}

function HeadlineCard({ label, value }: { label: string; value: string }) {
  return (
    <Card>
      <CardContent className="p-4">
        <p className="text-xs text-muted-foreground uppercase tracking-wide">{label}</p>
        <p className="text-2xl font-bold tabular-nums">{value}</p>
      </CardContent>
    </Card>
  );
}

function ChartCard({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <Card>
      <CardHeader className="pb-2">
        <CardTitle className="text-base">{title}</CardTitle>
      </CardHeader>
      <CardContent>{children}</CardContent>
    </Card>
  );
}

function PageNumbers({
  page, totalPages, onJump,
}: { page: number; totalPages: number; onJump: (p: number) => void }) {
  const pages: (number | "…")[] = [];
  const window = 1;
  for (let p = 1; p <= totalPages; p++) {
    if (p === 1 || p === totalPages || (p >= page - window && p <= page + window)) {
      pages.push(p);
    } else if (pages[pages.length - 1] !== "…") {
      pages.push("…");
    }
  }
  return (
    <div className="flex items-center gap-1 text-sm">
      {pages.map((p, i) =>
        p === "…" ? (
          <span key={`e${i}`} className="px-2 text-muted-foreground">…</span>
        ) : (
          <button
            key={p}
            onClick={() => onJump(p)}
            className={`min-w-8 rounded px-2 py-1 tabular-nums ${
              p === page
                ? "bg-primary text-primary-foreground"
                : "hover:bg-accent text-muted-foreground"
            }`}
          >
            {p}
          </button>
        ),
      )}
    </div>
  );
}
