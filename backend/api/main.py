from fastapi import FastAPI

from api.routers import pairs, traits


app = FastAPI(title="Binômes ressources")
app.include_router(pairs.router)
app.include_router(traits.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
