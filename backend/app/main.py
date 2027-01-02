from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.core.database import Base, engine
from app.models import family_connection, medicine, user  # noqa: F401
from app.routes import auth, family_connection as connection_routes, medicine as medicine_routes, users


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    description=(
        "Backend API for TabletTime: role-based user management, JWT authentication, "
        "family connections, and medicine management."
    ),
    lifespan=lifespan,
)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "service": settings.APP_NAME}


app.include_router(auth.router)
app.include_router(users.router)
app.include_router(connection_routes.router)
app.include_router(medicine_routes.router)
