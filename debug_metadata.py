from ace.storage.database import Base
from ace.storage import orm_models

with open('metadata_out.txt', 'w') as f:
    f.write(str(list(Base.metadata.tables.keys())))