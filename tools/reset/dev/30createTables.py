from roback.database.database import get_engine
from roback.database.createdatabase import create_tables

database = "robackdb"
print(f"\tCreating Tables in Database: {database}...")
engine = get_engine()
create_tables(engine)

print("\nTables Created...")
