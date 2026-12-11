"""Seed database with 600 stamps from Igor's txt files.

This script parses all txt files in the data directories and bulk-inserts
the resulting stamp records into the PostgreSQL database using SQLAlchemy.

Usage:
    python -m app.utils.seed_db

or:
    cd backend && python -m app.utils.seed_db
"""

from pathlib import Path

from app.utils.parser import parse_directory
from app.db.models import Stamp, Base
from app.db.session import engine, SessionLocal


def main() -> None:
    # Parse all stamp files from the expected directories
    # Based on the task description, Igor's files are in rusMarki and EnglMarki
    # Use relative path resolution: parents[2] / "rusMarki" from the project root
    base_dir = Path.cwd().resolve().parents[2] / "rusMarki"
    engl_dir = Path.cwd().resolve().parents[2] / "EnglMarki"

    all_stamps: list[dict] = []

    if base_dir.exists():
        all_stamps.extend(parse_directory(base_dir))
    if engl_dir.exists():
        all_stamps.extend(parse_directory(engl_dir))

    if not all_stamps:
        print("No stamp files found. Check the directory paths.")
        return

    # Prepare plain dicts for bulk insert (bulk_insert_mappings expects mappings)
    # Convert price to float as the DB column is Numeric
    rows = [
        {"name": s["name"], "price": float(s["price"]), "url": s.get("url")}
        for s in all_stamps
        if s.get("name") and s.get("price")
    ]

    if not rows:
        print("No valid stamp records to insert (missing name/price).")
        return

    # Insert into the database using bulk insert
    db: Session = SessionLocal()
    try:
        db.bulk_insert_mappings(Stamp, rows)
        db.commit()
        print(f"Successfully inserted {len(rows)} stamps into the database.")
    except Exception as e:
        db.rollback()
        print(f"Error inserting stamps: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()