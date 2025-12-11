from roback.functions import getObjectID
from roback.database.database import get_db
from roback.functions import getPrimaryUrl, getSecondaryUrl
from sqlalchemy.engine.base import Engine


def test_get_uuid():
    assert len(getObjectID()) == 32


def test_get_db():
    db = next(get_db())
    assert isinstance(db.bind, Engine)


def test_getPrimaryUrl():
    newPrimaryUrl = getPrimaryUrl()
    assert len(newPrimaryUrl) == 32


db = next(get_db())


def test_getSecondaryUrl():
    newSecondaryUrl = getSecondaryUrl(db)
    assert newSecondaryUrl is not None
