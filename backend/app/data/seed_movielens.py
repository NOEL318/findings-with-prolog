"""Script de seed para llenar SQLite con películas + embeddings.

Uso:
    python -m app.data.seed_movielens --source=embedded
    python -m app.data.seed_movielens --source=movielens --limit=5000
"""
import argparse
import json
import re
from pathlib import Path

import pandas as pd

from app.data.db import make_engine, make_session_factory
from app.data.models import Base, Movie, Profile

MOVIELENS_CSV = (
    Path(__file__).resolve().parent.parent.parent
    / "data_cache"
    / "ml-latest-small"
    / "movies.csv"
)
_YEAR_RE = re.compile(r"\((\d{4})\)\s*$")


EMBEDDED_MOVIES = [
    {"id": "m1", "title": "Inception", "genres": ["Sci-Fi", "Action"], "language": "en", "year": 2010,
     "synopsis": "Ladrón entra en sueños para implantar una idea."},
    {"id": "m2", "title": "Interstellar", "genres": ["Sci-Fi", "Drama"], "language": "en", "year": 2014,
     "synopsis": "Astronautas cruzan agujero de gusano para salvar humanidad."},
    {"id": "m3", "title": "The Matrix", "genres": ["Sci-Fi", "Action"], "language": "en", "year": 1999,
     "synopsis": "Hacker descubre que la realidad es una simulación."},
    {"id": "m4", "title": "La La Land", "genres": ["Musical", "Romance"], "language": "en", "year": 2016,
     "synopsis": "Pianista de jazz y actriz se enamoran en Los Ángeles."},
    {"id": "m5", "title": "The Notebook", "genres": ["Romance", "Drama"], "language": "en", "year": 2004,
     "synopsis": "Pareja recuerda su historia de amor a lo largo de la vida."},
    {"id": "m6", "title": "Whiplash", "genres": ["Drama", "Music"], "language": "en", "year": 2014,
     "synopsis": "Joven baterista bajo un mentor exigente y cruel."},
    {"id": "m7", "title": "Tenet", "genres": ["Sci-Fi", "Action"], "language": "en", "year": 2020,
     "synopsis": "Agente manipula el tiempo para evitar la tercera guerra mundial."},
    {"id": "m8", "title": "Pride & Prejudice", "genres": ["Romance", "Drama"], "language": "en", "year": 2005,
     "synopsis": "Romance en la Inglaterra del siglo XIX entre clases sociales."},
]


def seed_embedded(session):
    """Carga las 8 películas del PDF + 3 perfiles."""
    from app.embeddings.encoder import get_encoder

    encoder = get_encoder()
    for m in EMBEDDED_MOVIES:
        vec = encoder.encode(m["synopsis"]).tolist()
        movie = Movie(
            id=m["id"], title=m["title"], genres=m["genres"],
            language=m["language"], year=m["year"],
            synopsis=m["synopsis"], embedding=vec,
        )
        session.merge(movie)

    seeds_path = Path(__file__).resolve().parent.parent / "profiles" / "seeds.json"
    profiles = json.loads(seeds_path.read_text())
    for p in profiles:
        prof = Profile(
            id=p["id"], name=p["name"], description=p["description"],
            favorite_genres=p["favorite_genres"], language=p["language"],
            year_min=p["year_min"], year_max=p["year_max"],
        )
        session.merge(prof)

    session.commit()


def _parse_title_year(raw_title: str) -> tuple[str, int]:
    m = _YEAR_RE.search(raw_title)
    if not m:
        return raw_title.strip(), 0
    year = int(m.group(1))
    title = _YEAR_RE.sub("", raw_title).strip()
    return title, year


def _parse_genres(raw: str) -> list[str]:
    if not raw or raw == "(no genres listed)":
        return ["Unknown"]
    return raw.split("|")


def _synopsis(title: str, year: int, genres: list[str]) -> str:
    genres_str = ", ".join(genres)
    if year:
        return f"{title} es una película de {year} de los géneros {genres_str}."
    return f"{title} es una película de los géneros {genres_str}."


def seed_movielens(session, limit: int, csv_path: Path = MOVIELENS_CSV) -> int:
    """Carga `limit` películas de MovieLens con embeddings batch."""
    from app.embeddings.encoder import get_encoder

    if not csv_path.exists():
        raise FileNotFoundError(
            f"No encontré {csv_path}. Bajá ml-latest-small.zip de "
            "https://files.grouplens.org/datasets/movielens/ml-latest-small.zip "
            "y descomprimilo en backend/data_cache/."
        )

    df = pd.read_csv(csv_path).head(limit)

    rows = []
    for _, r in df.iterrows():
        title, year = _parse_title_year(str(r["title"]))
        genres = _parse_genres(str(r["genres"]))
        rows.append(
            {
                "id": f"ml_{int(r['movieId'])}",
                "title": title,
                "genres": genres,
                "language": "en",
                "year": year,
                "synopsis": _synopsis(title, year, genres),
            }
        )

    existing_ids = {
        mid for (mid,) in session.query(Movie.id).filter(
            Movie.id.in_([r["id"] for r in rows])
        )
    }
    new_rows = [r for r in rows if r["id"] not in existing_ids]
    if not new_rows:
        print("Nada que insertar — todas las películas ya existen.")
        return 0

    print(f"Generando embeddings para {len(new_rows)} películas...")
    encoder = get_encoder()
    synopses = [r["synopsis"] for r in new_rows]
    embeddings = encoder._model.encode(
        synopses,
        batch_size=64,
        normalize_embeddings=True,
        show_progress_bar=True,
        convert_to_numpy=True,
    )
    for row, vec in zip(new_rows, embeddings):
        row["embedding"] = vec.tolist()

    session.bulk_insert_mappings(Movie, new_rows)
    session.commit()
    return len(new_rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", choices=["embedded", "movielens"], default="embedded")
    parser.add_argument("--limit", type=int, default=5000, help="Cantidad de pelis a cargar (solo movielens)")
    parser.add_argument("--db", default=None, help="Path al SQLite, default: backend/moviemood.db")
    args = parser.parse_args()

    db_path = args.db or "moviemood.db"
    engine = make_engine(db_path)
    Base.metadata.create_all(engine)
    SessionLocal = make_session_factory(engine)
    session = SessionLocal()

    if args.source == "embedded":
        seed_embedded(session)
        print(f"Seeded {len(EMBEDDED_MOVIES)} movies and 3 profiles into {db_path}")
    else:
        inserted = seed_movielens(session, limit=args.limit)
        print(f"Insertadas {inserted} películas de MovieLens en {db_path}")


if __name__ == "__main__":
    main()
