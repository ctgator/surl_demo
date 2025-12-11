import pytest
import warnings
import datetime

from typing import Generator
from roback.database.createdatabase import create_tables, delete_tables
from roback.database.users import (
    db_add_user,
    db_delete_user,
    db_alter_user,
    db_list_user,
    db_get_username,
    db_get_userid,
)
from roback.database.storageobjects import (
    StorageObject,
    db_list_sos_by_owner,
    db_add_storage_object,
)


def warn(*args, **kwargs):
    pass


warnings.warn = warn
with warnings.catch_warnings():
    warnings.filterwarnings("ignore", category=DeprecationWarning)
    from sqlalchemy import StaticPool, create_engine
    from sqlalchemy.orm import sessionmaker, Session

DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}, poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="module", autouse=True)
def setup():
    create_tables(engine)
    print("setup ran!")
    session = next(get_db())
    db_add_user("user0002", 22, "<PASSWORD>", False, session)
    so = StorageObject(
        object_id="1234567890",
        owner_id=1,
        filename="testfile.txt",
        size=100,
        created_at=datetime.datetime.now(),
        is_deleted=False,
        shared_count=0,
        q_location="",
        o_location="",
        primary_url="http://localhost:5000/1234567890",
        secondary_url="",
        object_status="active",
        contract="",
    )
    newso = db_add_storage_object(so, session)
    assert newso.object_id == so.object_id


# @pytest.fixture(scope="module", autouse=True)
def teardown():
    delete_tables(engine)
    print("teardown ran!")


db = next(get_db())


def test_db_add_user():
    newuser = db_add_user("dbTestUser", 22, "<PASSWORDHASH>", False, db)
    assert newuser.username == "dbTestUser"
    assert newuser.password_hash == "<PASSWORDHASH>"
    deleted_user = db_delete_user(newuser.username, db)
    assert deleted_user.username == "dbTestUser"


def test_db_delete_user():
    newuser = db_add_user("dbTestUser", 22, "<PASSWORDHASH>", False, db)
    assert newuser.username == "dbTestUser"
    assert newuser.password_hash == "<PASSWORDHASH>"
    deleted_user = db_delete_user(newuser.username, db)
    assert deleted_user.username == "dbTestUser"


def test_db_list_user():
    newuser = db_add_user("dbTestUser", 22, "<PASSWORD>", False, db)
    assert newuser.username == "dbTestUser"
    assert newuser.password_hash == "<PASSWORD>"
    listuser = db_list_user(newuser.username, db)
    assert listuser.username == "dbTestUser"
    deleted_user = db_delete_user(newuser.username, db)
    assert deleted_user.username == "dbTestUser"


def test_db_alter_user():
    newuser = db_add_user("dbTestUser", 22, "<PASSWORD>", False, db)
    assert newuser.username == "dbTestUser"
    assert newuser.password_hash == "<PASSWORD>"
    assert newuser.disabled is False
    altered_user = db_alter_user(newuser.username, 22, True, db)
    assert altered_user.username == "dbTestUser"
    assert altered_user.password_hash == "<PASSWORD>"
    assert altered_user.disabled is True
    deleted_user = db_delete_user(newuser.username, db)
    assert deleted_user.username == "dbTestUser"


def test_db_get_username():
    newuser = db_add_user("dbTestUser", 22, "<PASSWORD>", False, db)
    assert newuser.username == "dbTestUser"

    username = db_get_username(newuser.userid, db)
    assert username == "dbTestUser"

    deleted_user = db_delete_user(newuser.username, db)
    assert deleted_user.username == "dbTestUser"


def test_db_get_user_by_id():
    newuser = db_add_user("dbTestUser", 22, "<PASSWORD>", False, db)
    assert newuser.username == "dbTestUser"

    userid = db_get_userid(newuser.username, db)
    assert userid == newuser.userid

    deleted_user = db_delete_user(newuser.username, db)
    assert deleted_user.username == "dbTestUser"


def test_db_list_sos_by_owner():
    username = "user0002"
    soList = db_list_sos_by_owner(username, db)
    assert len(soList) > 0


def test_db_list_so_by_objid():
    username = "user0002"
    soList = db_list_sos_by_owner(username, db)
    assert len(soList) > 0
