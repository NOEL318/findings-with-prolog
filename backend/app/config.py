"""Settings de la app."""
import os
from pathlib import Path


class Settings:
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dim: int = 384
    default_k: int = 10
    max_k: int = 50
    latency_budget_ms: float = 300.0
    project_root: Path = Path(__file__).resolve().parent.parent

    @property
    def db_path(self) -> str:
        return os.environ.get("MOVIEMOOD_DB", "moviemood.db")


settings = Settings()
