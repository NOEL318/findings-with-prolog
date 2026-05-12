"""FastAPI app de MovieMood."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="MovieMood Backend", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    prolog_ok = False
    try:
        from pyswip import Prolog  # noqa: F401
        prolog_ok = True
    except Exception:
        pass
    return {"status": "ok", "prolog": prolog_ok}


from app.api import profile as profile_api
app.include_router(profile_api.router)

from app.api import recommend as recommend_api
app.include_router(recommend_api.router)

from app.api import refine as refine_api
app.include_router(refine_api.router)

from app.api import filter_ as filter_api
app.include_router(filter_api.router)

from app.api import feedback as feedback_api
app.include_router(feedback_api.router)

from app.api import metrics as metrics_api
app.include_router(metrics_api.router)

from app.api import catalog as catalog_api
app.include_router(catalog_api.router)
