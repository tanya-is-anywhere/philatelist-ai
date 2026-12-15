"""Seed database with stamps from Igor's txt files.

Usage:
    cd backend && python -m app.utils.seed_db
"""

from __future__ import annotations

import logging
from pathlib import Path

from sqlalchemy.orm import Session

from app.db.models import Stamp
from app.db.session import SessionLocal
from app.utils.logger import setup_logging
from app.utils.parser import parse_directory

logger = logging.getLogger(__name__)


def _stamp_dirs() -> list[Path]:
    """Return directories with Igor's stamp txt files relative to backend/."""
    backend_dir = Path(__file__).resolve().parents[2]
    return [
        backend_dir / "rusMarki",
        backend_dir / "EnglMarki",
    ]


def main() -> None:
    setup_logging()

    all_stamps: list[dict] = []

    for directory in _stamp_dirs():
        if directory.exists():
            stamps = parse_directory(directory)
            logger.info("Parsed %d stamps from %s", len(stamps), directory)
            all_stamps.extend(stamps)
        else:
            logger.warning("Directory not found, skipping: %s", directory)

    if not all_stamps:
        logger.error(
            "No stamp files found. Check directories: rusMarki, EnglMarki."
        )
        return

    rows = [
        {
            "name": s["name"],
            "price": s["price"],
            "url": s.get("url"),
        }
        for s in all_stamps
        if s.get("name") and s.get("price") is not None
    ]

    if not rows:
        logger.error("No valid stamp records to insert.")
        return

    logger.info("Prepared %d valid records for insertion", len(rows))

    db: Session = SessionLocal()
    try:
        db.bulk_insert_mappings(Stamp, rows)
        db.commit()
        logger.info(
            "Successfully inserted %d stamps into the database.", len(rows)
        )
    except Exception:
        db.rollback()
        logger.exception("Error inserting stamps")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()