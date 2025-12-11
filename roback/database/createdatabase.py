from roback.database.database import Base
from roback.database.users import User
from roback.database.otherobjects import NLurls
from roback.database.storageobjects import StorageObject


def create_tables(engine):
    Base.metadata.create_all(bind=engine)


def delete_tables(engine):
    Base.metadata.drop_all(bind=engine)
