import os
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from ..auth import get_current_admin
from ..database import get_db
from ..models import AdminUser, Announcement, Event, OfficeBearer

router = APIRouter(prefix="/api/images", tags=["images"])

IMAGE_DIR = Path(os.environ.get("PARK63_UPLOAD_DIR", "uploads")) / "images"
IMAGE_DIR.mkdir(parents=True, exist_ok=True)

MAX_IMAGE_BYTES = 10 * 1024 * 1024  # 10 MB
ALLOWED_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp", "image/avif"}

MODELS = {
    "announcements": Announcement,
    "events": Event,
    "bearers": OfficeBearer,
}


def _get_item(db: Session, kind: str, item_id: int):
    model = MODELS.get(kind)
    if model is None:
        raise HTTPException(status_code=404, detail="Unknown resource type")
    obj = db.get(model, item_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Item not found")
    return obj


@router.get("/{filename}")
def get_image(filename: str):
    path = (IMAGE_DIR / filename).resolve()
    if not path.is_file() or IMAGE_DIR.resolve() not in path.parents:
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(path)


@router.post("/{kind}/{item_id}", status_code=200)
async def upload_image(
    kind: str,
    item_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    obj = _get_item(db, kind, item_id)

    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="Only JPEG/PNG/GIF/WebP/AVIF images are allowed")
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Empty file")
    if len(data) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=413, detail="Image too large (max 10 MB)")

    ext = Path(file.filename or "img").suffix.lower()[:8] or ".jpg"
    stored_name = f"{uuid.uuid4().hex}{ext}"
    (IMAGE_DIR / stored_name).write_bytes(data)

    old = obj.image_filename
    obj.image_filename = stored_name
    db.commit()

    if old:
        old_path = IMAGE_DIR / old
        if old_path.exists():
            old_path.unlink()

    return {"image_filename": stored_name}


@router.delete("/{kind}/{item_id}", status_code=204)
def delete_image(
    kind: str,
    item_id: int,
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    obj = _get_item(db, kind, item_id)
    old = obj.image_filename
    obj.image_filename = None
    db.commit()
    if old:
        old_path = IMAGE_DIR / old
        if old_path.exists():
            old_path.unlink()
