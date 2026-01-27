from datetime import datetime

from pydantic import BaseModel, Field


class MapPointCommentCreate(BaseModel):
    latitude: float = Field(..., ge=-90, le=90, description="Latitude coordinate")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude coordinate")
    comment: str = Field(..., min_length=1, max_length=2000)


class MapPointCommentUpdate(BaseModel):
    latitude: float | None = Field(None, ge=-90, le=90)
    longitude: float | None = Field(None, ge=-180, le=180)
    comment: str | None = Field(None, min_length=1, max_length=2000)


class MapPointCommentResponse(BaseModel):
    id: int
    user_id: int
    latitude: float
    longitude: float
    comment: str
    created_at: datetime

    model_config = {"from_attributes": True}


class MapPointCommentListResponse(BaseModel):
    items: list[MapPointCommentResponse]
    total: int
    page: int
    page_size: int
