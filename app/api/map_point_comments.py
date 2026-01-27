from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.map_point_comment import MapPointComment
from app.models.user import User
from app.schemas.map_point_comment import (
    MapPointCommentCreate,
    MapPointCommentListResponse,
    MapPointCommentResponse,
    MapPointCommentUpdate,
)

router = APIRouter(prefix="/map-point-comments", tags=["map-point-comments"])


@router.post(
    "", response_model=MapPointCommentResponse, status_code=status.HTTP_201_CREATED
)
async def create_map_point_comment(
    data: MapPointCommentCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> MapPointComment:
    """Create a new map point comment."""
    comment = MapPointComment(
        user_id=current_user.id,
        latitude=data.latitude,
        longitude=data.longitude,
        comment=data.comment,
    )
    db.add(comment)
    await db.commit()
    await db.refresh(comment)
    return comment


@router.get("", response_model=MapPointCommentListResponse)
async def list_map_point_comments(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
) -> MapPointCommentListResponse:
    """List all map point comments for the current user (excluding soft-deleted)."""
    query = select(MapPointComment).where(
        MapPointComment.user_id == current_user.id,
        MapPointComment.deleted_at.is_(None),
    )

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    # Apply pagination
    query = query.order_by(MapPointComment.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    items = list(result.scalars().all())

    return MapPointCommentListResponse(
        items=items, total=total, page=page, page_size=page_size
    )


@router.get("/{comment_id}", response_model=MapPointCommentResponse)
async def get_map_point_comment(
    comment_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> MapPointComment:
    """Get a specific map point comment by ID."""
    result = await db.execute(
        select(MapPointComment).where(
            MapPointComment.id == comment_id,
            MapPointComment.user_id == current_user.id,
            MapPointComment.deleted_at.is_(None),
        )
    )
    comment = result.scalar_one_or_none()

    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Map point comment not found",
        )

    return comment


@router.put("/{comment_id}", response_model=MapPointCommentResponse)
async def update_map_point_comment(
    comment_id: int,
    data: MapPointCommentUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> MapPointComment:
    """Update a map point comment."""
    result = await db.execute(
        select(MapPointComment).where(
            MapPointComment.id == comment_id,
            MapPointComment.user_id == current_user.id,
            MapPointComment.deleted_at.is_(None),
        )
    )
    comment = result.scalar_one_or_none()

    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Map point comment not found",
        )

    # Update only provided fields
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(comment, field, value)

    await db.commit()
    await db.refresh(comment)
    return comment


@router.delete("/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_map_point_comment(
    comment_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    """Soft delete a map point comment."""
    result = await db.execute(
        select(MapPointComment).where(
            MapPointComment.id == comment_id,
            MapPointComment.user_id == current_user.id,
            MapPointComment.deleted_at.is_(None),
        )
    )
    comment = result.scalar_one_or_none()

    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Map point comment not found",
        )

    # Soft delete by setting deleted_at
    comment.deleted_at = func.now()
    await db.commit()
