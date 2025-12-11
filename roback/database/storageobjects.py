from sqlalchemy import (
    Column,
    BigInteger,
    Integer,
    String,
    Boolean,
    ForeignKey,
)
from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from pydantic import BaseModel
from typing import List

from roback.database.users import db_get_userid
from roback.appconfig import ObjectStatus
from roback.database.database import Base


class StorageObject(Base):
    __tablename__ = "storageobject_table"
    object_id: Mapped[str] = mapped_column(primary_key=True, index=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("user_table.userid"))
    filename = Column(String)
    size = Column(BigInteger)
    created_at = Column(String, default=datetime.now(timezone.utc).isoformat())
    is_deleted = Column(Boolean, default=False)
    shared_count = Column(Integer, default=0)
    q_location = Column(String, default=None)
    o_location = Column(String, default=None)
    primary_url = Column(String, default=None)
    secondary_url = Column(String, default=None)
    object_status = Column(Integer, default=int(ObjectStatus.EMPTY_OBJECT))
    contract = Column(String, default=None)

    def __repr__(self) -> str:
        return "<StorageObject(object_id='%s', owner='%s')>" % (
            self.object_id,
            self.owner_id,
        )

    def fill_fields(self, dict):
        for k, v in dict.items():
            setattr(self, k, v)


class StorageObjectInput_Pydantic(BaseModel):
    filename: str
    size: int
    owner_id: int
    q_location: str
    primary_url: str
    secondary_url: str
    object_status: int
    contract: str


class StorageObjectOutput_Pydantic(BaseModel):
    object_id: str
    owner_id: int
    filename: str
    size: int
    #    created_at: float
    #    is_deleted: bool = False
    #    shared_count: int = 0
    #    q_location: str = ""
    #    o_location: str = ""
    primary_url: str = ""
    secondary_url: str = ""


class StorageObjectDB_Pydantic(BaseModel):
    object_id: str
    owner_id: int
    filename: str
    size: int
    created_at: datetime
    is_deleted: bool = False
    shared_count: int = 0
    q_location: str = ""
    o_location: str = ""
    primary_url: str = ""
    secondary_url: str = ""
    object_status: int
    contract: str = ""

    def fill_fields(self, dict):
        for k, v in dict.items():
            setattr(self, k, v)


def db_add_storage_object(so: StorageObject, session: Session) -> StorageObject:
    session.add(so)
    session.commit()
    session.refresh(so)
    return so


def db_alter_storage_object(so: StorageObject, session: Session) -> StorageObject:
    return so


def delete_storage_object(url: str, session: Session) -> StorageObject:
    so = session.query(StorageObject).filter(StorageObject.primary_url == url)
    return so


def db_list_so_by_primary_objid(objid: str, session: Session) -> StorageObject:
    so = session.query(StorageObject).filter(StorageObject.object_id == objid).first()
    return so


def db_list_so_by_primary_url(url: str, session: Session) -> StorageObject:
    so = session.query(StorageObject).filter(StorageObject.primary_url == url).first()
    return so


def db_list_so_by_secondary_url(url: str, session: Session) -> StorageObject:
    so = session.query(StorageObject).filter(StorageObject.secondary_url == url).first()
    return so


def db_list_sos_by_owner(username: str, session: Session) -> List[StorageObject]:
    userid = db_get_userid(username, session)
    soList = session.query(StorageObject).filter(StorageObject.owner_id == userid).all()
    if len(soList) == 0:
        return []
    return soList
