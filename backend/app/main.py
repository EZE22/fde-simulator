"""Create the FastAPI application."""

from fastapi import FastAPI

app = FastAPI(title="FDE Simulator")


@app.get("/health")
def read_health() -> dict[str, str]:
    """Report that the app is running, so the host knows it can send traffic."""
    return {"status": "ok"}
