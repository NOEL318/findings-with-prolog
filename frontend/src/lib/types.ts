// Espejo de los Pydantic models del backend (app/api/*.py).

export interface ProfileOut {
  id: string;
  name: string;
  description: string;
  favorite_genres: string[];
  language: string;
  year_min: number;
  year_max: number;
}

export interface ProfileUpdate {
  favorite_genres?: string[];
  language?: string;
  year_min?: number;
  year_max?: number;
}

export interface Weights {
  w1: number;
  w2: number;
  w3: number;
  w4: number;
}

export interface ScoreBreakdown {
  sim: number;
  rel_pref: number;
  div: number;
  penal_lat: number;
}

export interface RankedItem {
  movie_id: string;
  title: string;
  score: number;
  breakdown: ScoreBreakdown;
  why: string;
}

export interface StateSnapshot {
  latency_ms: number;
  candidates_after_filter: number;
  history_size: number;
}

export interface RecommendIn {
  user_id: string;
  k?: number;
  query?: string;
  weights?: Weights;
}

export interface RecommendOut {
  items: RankedItem[];
  weights_used: Weights;
  state_snapshot: StateSnapshot;
}

export interface RefineOut extends RecommendOut {
  query_used: string;
}

export interface FilterOut {
  candidates: string[];
  count: number;
}

export interface FeedbackIn {
  user_id: string;
  movie_id: string;
  rating: number;
}

export interface HealthOut {
  status: string;
  prolog: boolean;
}

export interface MovieListItem {
  id: string;
  title: string;
  year: number;
  genres: string[];
  language: string;
}

export interface MoviesPage {
  items: MovieListItem[];
  page: number;
  page_size: number;
  total: number;
  total_pages: number;
}

export interface CatalogStats {
  total_movies: number;
  total_genres: number;
  year_min: number;
  year_max: number;
  by_genre: { genre: string; count: number }[];
  by_decade: { decade: number; count: number }[];
  by_language: { language: string; count: number }[];
  top_genre_pairs: { pair: string; count: number }[];
}
