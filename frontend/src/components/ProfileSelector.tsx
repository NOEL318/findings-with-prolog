import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { useSelectedProfileId } from "@/hooks/useProfile";
import { cn } from "@/lib/utils";

// Espejo de backend/app/profiles/seeds.json.
const SEED_PROFILES = [
  {
    id: "scifi-fan",
    name: "Fan de Sci-Fi",
    description:
      "Fan de ciencia ficción dura, viajes en el tiempo, distopías y exploración espacial.",
    genres: ["Sci-Fi", "Action"],
  },
  {
    id: "romance-lover",
    name: "Amante del romance",
    description:
      "Le encantan las historias de amor, los dramas emocionales y los personajes que evolucionan.",
    genres: ["Romance", "Drama"],
  },
  {
    id: "auteur",
    name: "Cinéfilo de autor",
    description:
      "Aprecia el cine de autor, dramas musicales y películas con dirección distintiva.",
    genres: ["Drama", "Music"],
  },
];

export default function ProfileSelector() {
  const { id, setId } = useSelectedProfileId();
  return (
    <div className="grid gap-4 md:grid-cols-3">
      {SEED_PROFILES.map((p) => (
        <Card
          key={p.id}
          className={cn(
            "cursor-pointer transition-all hover:shadow-md",
            id === p.id && "ring-2 ring-primary",
          )}
          onClick={() => setId(p.id)}
        >
          <CardHeader>
            <CardTitle>{p.name}</CardTitle>
            <CardDescription>{p.description}</CardDescription>
          </CardHeader>
          <CardContent className="flex items-center justify-between">
            <div className="flex flex-wrap gap-1">
              {p.genres.map((g) => (
                <Badge key={g} variant="secondary">{g}</Badge>
              ))}
            </div>
            <Button
              size="sm"
              variant={id === p.id ? "default" : "outline"}
              onClick={(e) => { e.stopPropagation(); setId(p.id); }}
            >
              {id === p.id ? "Seleccionado" : "Seleccionar"}
            </Button>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
