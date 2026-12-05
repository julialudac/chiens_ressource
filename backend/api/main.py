from fastapi import FastAPI

from api.routers import pairs


app = FastAPI(title="Binômes ressources")
app.include_router(pairs.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
