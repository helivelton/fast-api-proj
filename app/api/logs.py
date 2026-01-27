from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_admin_user, get_db
from app.models.request_log import RequestLog
from app.models.user import User

router = APIRouter(prefix="/logs", tags=["logs"])


class RequestLogResponse(BaseModel):
    id: int
    method: str
    path: str
    status_code: int
    client_ip: str | None
    user_agent: str | None
    user_id: int | None
    duration_ms: int | None
    request_body: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class RequestLogListResponse(BaseModel):
    items: list[RequestLogResponse]
    total: int
    page: int
    page_size: int


@router.get("/requests", response_model=RequestLogListResponse)
async def list_request_logs(
    admin: Annotated[User, Depends(get_admin_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    method: str | None = Query(None),
    path: str | None = Query(None),
    status_code: int | None = Query(None),
) -> RequestLogListResponse:
    query = select(RequestLog)

    if method:
        query = query.where(RequestLog.method == method.upper())
    if path:
        query = query.where(RequestLog.path.contains(path))
    if status_code:
        query = query.where(RequestLog.status_code == status_code)

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    # Get paginated results
    query = query.order_by(RequestLog.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    items = list(result.scalars().all())

    return RequestLogListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
    )
