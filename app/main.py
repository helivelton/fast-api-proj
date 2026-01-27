from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

import subprocess
import sys

from fastapi import FastAPI
from sqlalchemy import select

from app.api import auth, health, logs, map_point_comments
from app.core.config import settings
from app.core.database import async_session_maker
from app.core.security import hash_password
from app.middleware import RequestLoggerMiddleware
from app.models import User, RequestLog, MapPointComment  # noqa: F401 - needed for Base.metadata


def run_migrations() -> None:
    """Run pending Alembic migrations via subprocess to avoid async conflicts."""
    result = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"Migration failed: {result.stderr}")
        raise RuntimeError(f"Alembic migration failed: {result.stderr}")
    print("Database migrations completed.")


async def create_admin_user() -> None:
    """Create admin user from env vars if not exists."""
    if not settings.ADMIN_EMAIL or not settings.ADMIN_PASSWORD:
        return

    async with async_session_maker() as db:
        result = await db.execute(select(User).where(User.email == settings.ADMIN_EMAIL))
        user = result.scalar_one_or_none()

        if user is None:
            user = User(
                email=settings.ADMIN_EMAIL,
                hashed_password=hash_password(settings.ADMIN_PASSWORD),
                role="admin",
            )
            db.add(user)
            await db.commit()
            print(f"Admin user {settings.ADMIN_EMAIL} created.")
        elif user.role != "admin":
            user.role = "admin"
            await db.commit()
            print(f"User {settings.ADMIN_EMAIL} promoted to admin.")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    run_migrations()  # Only runs pending migrations (tracked in alembic_version table)
    await create_admin_user()
    yield


app = FastAPI(
    title="Helivelton's FastAPI",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(RequestLoggerMiddleware)

app.include_router(health.router, prefix="/api")
app.include_router(auth.router, prefix="/api")
app.include_router(logs.router, prefix="/api")
app.include_router(map_point_comments.router, prefix="/api")
