import type { ScoreBreakdown as Breakdown } from "@/lib/types";

const COMPONENTS: Array<{ key: keyof Breakdown; label: string; color: string; sign: 1 | -1 }> = [
  { key: "sim", label: "Parecido a lo que te gusta", color: "bg-blue-500", sign: 1 },
  { key: "rel_pref", label: "Ajuste a tu perfil", color: "bg-green-500", sign: 1 },
  { key: "div", label: "Variedad", color: "bg-purple-500", sign: 1 },
  { key: "penal_lat", label: "Penalización por demora", color: "bg-red-500", sign: -1 },
];

export default function ScoreBreakdown({ breakdown }: { breakdown: Breakdown }) {
  return (
    <div className="space-y-2 text-xs">
      {COMPONENTS.map((c) => {
        const value = breakdown[c.key];
        const width = Math.min(100, Math.max(0, value * 100));
        return (
          <div key={c.key} className="space-y-1">
            <div className="flex justify-between">
              <span className="text-muted-foreground">{c.label}</span>
              <span className="tabular-nums">
                {c.sign === -1 ? "−" : ""}{value.toFixed(3)}
              </span>
            </div>
            <div className="h-1.5 w-full rounded-full bg-muted">
              <div className={`${c.color} h-full rounded-full`} style={{ width: `${width}%` }} />
            </div>
          </div>
        );
      })}
    </div>
  );
}
