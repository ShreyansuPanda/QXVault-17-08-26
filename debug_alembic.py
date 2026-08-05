from sqlalchemy import create_engine, text
from ace.storage.config import get_settings

settings = get_settings()
engine = create_engine(settings.effective_database_url)
with engine.connect() as conn:
    result = conn.execute(text('SELECT * FROM alembic_version'))
    rows = result.fetchall()
    with open('alembic_version_out.txt', 'w') as f:
        f.write(str(rows))
    print('Current alembic_version:', rows)

# Now truncate
with engine.connect() as conn:
    conn.execute(text('TRUNCATE alembic_version'))
    conn.commit()
    print('Truncated alembic_version')