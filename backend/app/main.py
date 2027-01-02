from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.core.database import Base, engine
from app.models import (  # noqa: F401
    family_connection,
    medication_log,
    medicine,
    medicine_schedule,
    notification,
    user,
)
from app.routes import (
    auth,
    dashboard,
    family_connection as connection_routes,
    medication_log as log_routes,
    medicine as medicine_routes,
    medicine_schedule as schedule_routes,
    notification as notification_routes,
    users,
)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="0.2.0",
    description=(
        "Backend API for TabletTime: role-based user management, JWT authentication, "
        "family connections, medicine management, reminder scheduling, notifications, "
        "medication tracking, and adherence dashboard analytics."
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
app.include_router(schedule_routes.router)
app.include_router(notification_routes.router)
app.include_router(log_routes.router)
app.include_router(dashboard.router)
