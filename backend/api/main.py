from fastapi import FastAPI

from api.exception_handlers import register_exception_handlers
from api.routers import pairs, traits

app = FastAPI(title="Binômes ressources")
app.include_router(pairs.router)
app.include_router(traits.router)
register_exception_handlers(app)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
