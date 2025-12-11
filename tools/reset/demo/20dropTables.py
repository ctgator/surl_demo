import boto3
import json
from roback.database.database import get_engine
from roback.database.createdatabase import delete_tables

database = "robackdb"
print(f"\tDropping Tables in Database: {database}...")
engine = get_engine()
delete_tables(engine)

print("\nTables Dropped...")
