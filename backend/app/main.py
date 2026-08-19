from fastapi import FastAPI

from backend.app.api.routes import design
from backend.app.api.routes import health
from backend.app.api.routes import projects


app = FastAPI(
    title="Retaining Wall Design API",
    version="1.0.0",
    description="RCC retaining wall design application based on Indian design codes.",
)


app.include_router(
    health.router,
    prefix="/api",
    tags=["Health"],
)

app.include_router(
    design.router,
    prefix="/api",
    tags=["Design"],
)

app.include_router(
    projects.router,
    prefix="/api",
    tags=["Projects"],
)


@app.get("/")
def root():
    return {
        "name": "Retaining Wall Design API",
        "version": "1.0.0",
        "status": "running",
    }
