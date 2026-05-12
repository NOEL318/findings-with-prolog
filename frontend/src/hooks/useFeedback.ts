import { useEffect, useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import type { FeedbackIn } from "@/lib/types";

interface LocalFeedback {
  user_id: string;
  movie_id: string;
  movie_title: string;
  rating: number;
  timestamp: string;
}

const HISTORY_KEY = "moviemood.localHistory";

function loadLocalHistory(): LocalFeedback[] {
  try {
    const raw = localStorage.getItem(HISTORY_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch { return []; }
}

function appendLocalHistory(item: LocalFeedback) {
  const items = loadLocalHistory();
  items.unshift(item);
  localStorage.setItem(HISTORY_KEY, JSON.stringify(items.slice(0, 100)));
  window.dispatchEvent(new StorageEvent("storage", { key: HISTORY_KEY }));
}

export function useFeedback() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: FeedbackIn & { movie_title?: string }) =>
      api.feedback(body).then(() => {
        appendLocalHistory({
          user_id: body.user_id,
          movie_id: body.movie_id,
          movie_title: body.movie_title ?? body.movie_id,
          rating: body.rating,
          timestamp: new Date().toISOString(),
        });
        return { created: true };
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["recommend"] });
      qc.invalidateQueries({ queryKey: ["filter"] });
    },
  });
}

export function useLocalHistory(userId: string | null) {
  const [items, setItems] = useState<LocalFeedback[]>(() => loadLocalHistory());

  useEffect(() => {
    function onStorage(e: StorageEvent) {
      if (e.key === HISTORY_KEY) setItems(loadLocalHistory());
    }
    window.addEventListener("storage", onStorage);
    return () => window.removeEventListener("storage", onStorage);
  }, []);

  return userId ? items.filter((i) => i.user_id === userId) : [];
}
