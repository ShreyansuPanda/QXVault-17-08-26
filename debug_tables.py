from sqlalchemy import create_engine, inspect
from ace.storage.config import get_settings

settings = get_settings()
engine = create_engine(settings.effective_database_url)
insp = inspect(engine)
tables = insp.get_table_names()
with open('tables_out.txt', 'w') as f:
    f.write(str(tables))
print('Done writing tables_out.txt')