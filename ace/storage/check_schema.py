"""Schema verification utility."""

from __future__ import annotations

import sys

from sqlalchemy import create_engine, inspect

from .config import get_settings


def check_schema() -> None:
    """Print database schema information."""
    settings = get_settings()
    database_url = settings.effective_database_url

    # Mask password in output
    masked_url = database_url
    if "@" in database_url:
        prefix, rest = database_url.split("@", 1)
        if ":" in prefix:
            user, _ = prefix.rsplit(":", 1)
            masked_url = f"{user}:***@{rest}"

    print(f"Inspecting: {masked_url}", file=sys.stderr)

    engine = create_engine(database_url)
    insp = inspect(engine)

    tables = insp.get_table_names()
    print(f"Tables: {tables}")

    for table in tables:
        print(f"\nTable: {table}")
        cols = insp.get_columns(table)
        print("  Columns:")
        for c in cols:
            print(f"    {c['name']}: {c['type']} {'NULL' if c['nullable'] else 'NOT NULL'}")
        pk = insp.get_pk_constraint(table)
        print(f"  Primary Key: {pk['constrained_columns']}")
        idx = insp.get_indexes(table)
        print(f"  Indexes: {idx}")


if __name__ == "__main__":
    check_schema()