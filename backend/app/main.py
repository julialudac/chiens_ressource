from fastapi import FastAPI

app = FastAPI(title="Binômes ressources")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}