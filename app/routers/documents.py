import os
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from ..auth import get_current_admin
from ..database import get_db
from ..models import AdminUser, Document
from ..schemas import DocumentOut

router = APIRouter(prefix="/api/documents", tags=["documents"])

UPLOAD_DIR = Path(os.environ.get("PARK63_UPLOAD_DIR", "uploads"))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_UPLOAD_BYTES = 25 * 1024 * 1024  # 25 MB


@router.get("", response_model=list[DocumentOut])
def list_documents(db: Session = Depends(get_db)):
    return db.query(Document).order_by(Document.created_at.desc()).all()


@router.post("", response_model=DocumentOut, status_code=201)
async def upload_document(
    title: str = Form(...),
    description: str = Form(""),
    category: str = Form("general"),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Empty file")
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File too large (max 25 MB)")

    safe_ext = Path(file.filename or "file").suffix[:16]
    stored_name = f"{uuid.uuid4().hex}{safe_ext}"
    (UPLOAD_DIR / stored_name).write_bytes(data)

    obj = Document(
        title=title,
        description=description,
        category=category,
        filename=stored_name,
        original_filename=file.filename or stored_name,
        content_type=file.content_type or "application/octet-stream",
        file_size=len(data),
    )
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.get("/{item_id}/download")
def download_document(item_id: int, db: Session = Depends(get_db)):
    obj = db.get(Document, item_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Document not found")
    path = UPLOAD_DIR / obj.filename
    if not path.exists():
        raise HTTPException(status_code=404, detail="File missing on server")
    return FileResponse(
        path, media_type=obj.content_type, filename=obj.original_filename
    )


@router.delete("/{item_id}", status_code=204)
def delete_document(
    item_id: int,
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    obj = db.get(Document, item_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Document not found")
    path = UPLOAD_DIR / obj.filename
    db.delete(obj)
    db.commit()
    if path.exists():
        path.unlink()
