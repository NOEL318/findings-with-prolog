import type { RankedItem } from "@/lib/types";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { Button } from "@/components/ui/button";
import { Info } from "lucide-react";
import ScoreBreakdown from "./ScoreBreakdown";

export default function MovieCard({
  item,
  rank,
  onRate,
}: {
  item: RankedItem;
  rank: number;
  onRate?: (rating: number) => void;
}) {
  return (
    <Card>
      <CardHeader className="space-y-1">
        <div className="flex items-start justify-between gap-2">
          <CardTitle className="text-base">
            <span className="text-muted-foreground mr-2">#{rank}</span>
            {item.title}
          </CardTitle>
          <Badge variant="secondary" className="tabular-nums">{item.score.toFixed(3)}</Badge>
        </div>
        <p className="text-xs text-muted-foreground">{item.why}</p>
      </CardHeader>
      <CardContent className="space-y-3">
        <Popover>
          <PopoverTrigger asChild>
            <Button variant="outline" size="sm" className="w-full">
              <Info className="h-3.5 w-3.5 mr-1.5" /> ¿Por qué este?
            </Button>
          </PopoverTrigger>
          <PopoverContent className="w-80">
            <ScoreBreakdown breakdown={item.breakdown} />
          </PopoverContent>
        </Popover>
        {onRate && (
          <div className="flex gap-1 justify-center">
            {[1, 2, 3, 4, 5].map((r) => (
              <Button
                key={r} size="sm" variant="ghost" className="h-8 w-8 p-0"
                onClick={() => onRate(r)}
              >
                {"★".repeat(r)}
              </Button>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
