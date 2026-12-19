from datetime import datetime, date
from typing import Optional

from pydantic import BaseModel


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    username: str
    password: str


class AnnouncementBase(BaseModel):
    title: str
    content: str
    category: str = "general"
    is_pinned: bool = False


class AnnouncementCreate(AnnouncementBase):
    pass


class AnnouncementUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    category: Optional[str] = None
    is_pinned: Optional[bool] = None


class AnnouncementOut(AnnouncementBase):
    id: int
    image_filename: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class EventBase(BaseModel):
    title: str
    description: str = ""
    event_date: date
    location: str = ""


class EventCreate(EventBase):
    pass


class EventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    event_date: Optional[date] = None
    location: Optional[str] = None


class EventOut(EventBase):
    id: int
    image_filename: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class BearerBase(BaseModel):
    name: str
    role: str
    bio: str = ""
    sort_order: int = 0


class BearerCreate(BearerBase):
    pass


class BearerUpdate(BaseModel):
    name: Optional[str] = None
    role: Optional[str] = None
    bio: Optional[str] = None
    sort_order: Optional[int] = None


class BearerOut(BearerBase):
    id: int
    image_filename: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class DocumentOut(BaseModel):
    id: int
    title: str
    description: str
    category: str
    original_filename: str
    content_type: str
    file_size: int
    created_at: datetime

    class Config:
        from_attributes = True
