import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import type { RecommendIn } from "@/lib/types";

export function useRecommend(body: RecommendIn, enabled = true) {
  return useQuery({
    queryKey: ["recommend", body],
    queryFn: () => api.recommend(body),
    enabled: enabled && !!body.user_id,
    placeholderData: (prev) => prev,
  });
}
