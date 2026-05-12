import { Slider } from "@/components/ui/slider";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import type { Weights } from "@/lib/types";

export const DEFAULT_WEIGHTS: Weights = { w1: 0.60, w2: 0.20, w3: 0.15, w4: 0.05 };

export default function WeightSliders({
  value, onChange,
}: {
  value: Weights;
  onChange: (w: Weights) => void;
}) {
  const items: Array<{ key: keyof Weights; label: string; hint: string }> = [
    { key: "w1", label: "Parecido a lo que te gusta", hint: "Qué tanto importa que se parezca a películas que ya viste o calificaste alto." },
    { key: "w2", label: "Ajuste a tu perfil", hint: "Qué tanto importan tus géneros, idioma y rango de años preferidos." },
    { key: "w3", label: "Variedad", hint: "Premia que la lista sea diversa y no repetitiva." },
    { key: "w4", label: "Velocidad", hint: "Penaliza si la búsqueda tardó más de lo permitido." },
  ];

  function update(key: keyof Weights, v: number) {
    onChange({ ...value, [key]: v });
  }

  return (
    <div className="space-y-4 rounded-lg border p-4">
      <div className="flex items-center justify-between">
        <h3 className="font-semibold">¿Qué priorizamos?</h3>
        <Button
          variant="ghost"
          size="sm"
          onClick={() => onChange(DEFAULT_WEIGHTS)}
          className="h-7 px-2 text-xs"
        >
          Restablecer
        </Button>
      </div>
      <p className="text-xs text-muted-foreground">
        Movelos en vivo. La importancia es relativa: sus pesos se normalizan automáticamente.
      </p>

      <div className="space-y-3">
        {items.map(({ key, label, hint }) => (
          <div key={key} className="space-y-1.5">
            <div className="flex items-center justify-between">
              <Label htmlFor={key}>{label}</Label>
              <span className="text-sm tabular-nums">{value[key].toFixed(2)}</span>
            </div>
            <Slider
              id={key}
              min={0} max={1} step={0.05}
              value={[value[key]]}
              onValueChange={(v) => update(key, v[0])}
            />
            <p className="text-xs text-muted-foreground">{hint}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
