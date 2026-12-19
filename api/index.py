"""Vercel serverless entrypoint.

Vercel's filesystem is read-only except /tmp, so the bundled SQLite db is
copied to /tmp on cold start and uploads go to /tmp/uploads. NOTE: /tmp is
ephemeral — data resets on cold starts/redeploys. For persistence, point
PARK63_DATABASE_URL at an external database instead.
"""

import os
import shutil
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent

_db_src = _ROOT / "park63.db"
_db_dst = Path("/tmp/park63.db")
if _db_src.exists() and not _db_dst.exists():
    shutil.copy(_db_src, _db_dst)

os.environ.setdefault("PARK63_DATABASE_URL", f"sqlite:///{_db_dst}")
os.environ.setdefault("PARK63_UPLOAD_DIR", "/tmp/uploads")

from app.main import app  # noqa: E402,F401
