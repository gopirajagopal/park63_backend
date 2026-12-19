from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import get_current_admin
from ..database import get_db
from ..models import AdminUser, Announcement
from ..schemas import AnnouncementCreate, AnnouncementOut, AnnouncementUpdate
from .images import IMAGE_DIR

router = APIRouter(prefix="/api/announcements", tags=["announcements"])


@router.get("", response_model=list[AnnouncementOut])
def list_announcements(db: Session = Depends(get_db)):
    return (
        db.query(Announcement)
        .order_by(Announcement.is_pinned.desc(), Announcement.created_at.desc())
        .all()
    )


@router.get("/{item_id}", response_model=AnnouncementOut)
def get_announcement(item_id: int, db: Session = Depends(get_db)):
    obj = db.get(Announcement, item_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Announcement not found")
    return obj


@router.post("", response_model=AnnouncementOut, status_code=201)
def create_announcement(
    body: AnnouncementCreate,
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    obj = Announcement(**body.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/{item_id}", response_model=AnnouncementOut)
def update_announcement(
    item_id: int,
    body: AnnouncementUpdate,
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    obj = db.get(Announcement, item_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Announcement not found")
    for key, value in body.model_dump(exclude_unset=True).items():
        setattr(obj, key, value)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/{item_id}", status_code=204)
def delete_announcement(
    item_id: int,
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    obj = db.get(Announcement, item_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Announcement not found")
    image = obj.image_filename
    db.delete(obj)
    db.commit()
    if image:
        path = IMAGE_DIR / image
        if path.exists():
            path.unlink()
