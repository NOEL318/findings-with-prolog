import type {
  ProfileOut, ProfileUpdate, RecommendIn, RecommendOut, RefineOut,
  FilterOut, FeedbackIn, HealthOut,
  MoviesPage, CatalogStats,
} from "./types";

export const BACKEND_URL_KEY = "moviemood.backendUrl";

export function getBackendUrl(): string | null {
  return localStorage.getItem(BACKEND_URL_KEY);
}

export function setBackendUrl(url: string) {
  const cleaned = url.trim().replace(/\/+$/, "");
  localStorage.setItem(BACKEND_URL_KEY, cleaned);
}

class ApiError extends Error {
  constructor(public status: number, public detail: string) {
    super(`API ${status}: ${detail}`);
  }
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const base = getBackendUrl();
  if (!base) throw new Error("Backend URL no configurada. Pégala en el header.");
  const res = await fetch(`${base}${path}`, {
    headers: { "Content-Type": "application/json", ...init.headers },
    ...init,
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail ?? detail;
    } catch { /* body not JSON */ }
    throw new ApiError(res.status, detail);
  }
  return res.json() as Promise<T>;
}

export const api = {
  health: () => request<HealthOut>("/health"),
  getProfile: (id: string) => request<ProfileOut>(`/profile/${id}`),
  updateProfile: (id: string, body: ProfileUpdate) =>
    request<ProfileOut>(`/profile/${id}/update`, { method: "POST", body: JSON.stringify(body) }),
  recommend: (body: RecommendIn) =>
    request<RecommendOut>("/recommend", { method: "POST", body: JSON.stringify(body) }),
  refine: (body: RecommendIn & { query: string }) =>
    request<RefineOut>("/refine", { method: "POST", body: JSON.stringify(body) }),
  filter: (user_id: string) =>
    request<FilterOut>("/filter", { method: "POST", body: JSON.stringify({ user_id }) }),
  feedback: (body: FeedbackIn) =>
    request<{ created: boolean }>("/feedback", { method: "POST", body: JSON.stringify(body) }),
  listMovies: (params: { page: number; page_size: number; q?: string; genre?: string }) => {
    const qs = new URLSearchParams({
      page: String(params.page),
      page_size: String(params.page_size),
    });
    if (params.q) qs.set("q", params.q);
    if (params.genre) qs.set("genre", params.genre);
    return request<MoviesPage>(`/movies?${qs.toString()}`);
  },
  catalogStats: () => request<CatalogStats>("/catalog/stats"),
};
