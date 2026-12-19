from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import get_current_admin
from ..database import get_db
from ..models import AdminUser, OfficeBearer
from ..schemas import BearerCreate, BearerOut, BearerUpdate
from .images import IMAGE_DIR

router = APIRouter(prefix="/api/bearers", tags=["bearers"])


@router.get("", response_model=list[BearerOut])
def list_bearers(db: Session = Depends(get_db)):
    return (
        db.query(OfficeBearer)
        .order_by(OfficeBearer.sort_order.asc(), OfficeBearer.id.asc())
        .all()
    )


@router.post("", response_model=BearerOut, status_code=201)
def create_bearer(
    body: BearerCreate,
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    obj = OfficeBearer(**body.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/{item_id}", response_model=BearerOut)
def update_bearer(
    item_id: int,
    body: BearerUpdate,
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    obj = db.get(OfficeBearer, item_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Office bearer not found")
    for key, value in body.model_dump(exclude_unset=True).items():
        setattr(obj, key, value)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/{item_id}", status_code=204)
def delete_bearer(
    item_id: int,
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    obj = db.get(OfficeBearer, item_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Office bearer not found")
    image = obj.image_filename
    db.delete(obj)
    db.commit()
    if image:
        path = IMAGE_DIR / image
        if path.exists():
            path.unlink()
