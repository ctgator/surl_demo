from sqlalchemy.orm import mapped_column, Session
from sqlalchemy import (
    Integer,
    String,
    Boolean,
)
from pydantic import BaseModel

from roback.database.database import Base


class UserNotFound(Exception):
    pass


class UserFound(Exception):
    pass


class User(Base):
    __tablename__ = "user_table"
    userid = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    groupid = mapped_column(Integer)
    username = mapped_column(String, unique=True, index=True)
    disabled = mapped_column(Boolean, default=False)
    password_hash = mapped_column(String)
    last_login = mapped_column(String, default="")

    def __init__(self, username, groupid, password_hash=None, disabled=False):
        self.username = username
        self.groupid = groupid
        self.password_hash = password_hash
        self.disabled = disabled

    def __repr__(self):
        return (
            "<User(userid='%d', username='%s', password_hash='%s', disabled=%s, last_login='%s')>"
            % (
                self.userid,
                self.username,
                self.password_hash,
                self.disabled,
                self.last_login,
            )
        )


class UserDB_Pydantic(BaseModel):
    userid: int
    groupid: int
    username: str
    disabled: bool = False
    password_hash: str | None = None
    last_login: str


class UserInput_Pydantic(BaseModel):
    username: str
    groupid: int
    password_hash: str | None = None
    disabled: bool = False


class UserOutput_Pydantic(BaseModel):
    userid: int
    groupid: int
    username: str
    disabled: bool = False
    last_login: str


def db_add_user(
    username: str, groupid: int, password_hash: str, disabled: bool, session: Session
) -> User:
    user = session.query(User).filter(User.username == username).first()
    if user is not None:
        raise UserFound(f"User with username {username} already exists")
    user_data = {
        "username": username,
        "groupid": groupid,
        "password_hash": password_hash,
        "disabled": disabled,
    }
    user_input = UserInput_Pydantic.model_validate(user_data)
    db_user = User(**user_input.model_dump())
    session.add(db_user)
    session.commit()
    return db_user


def db_alter_user(
    username: str,
    #    userid: int,
    groupid: int,
    #    password_hash: str,
    disabled: bool,
    session: Session,
) -> User:
    user = session.query(User).filter(User.username == username).first()
    if user is None:
        raise UserNotFound(f"User with username {username} does not exist")
    user.disabled = disabled
    user.groupid = groupid
    session.commit()
    return user


def db_delete_user(username: str, session: Session) -> User:
    user = session.query(User).filter(User.username == username).first()
    if user is None:
        raise UserNotFound(f"User with username {username} does not exist")
    session.delete(user)
    session.commit()
    return user


def enable_user(username: str, session: Session) -> User:
    user = session.query(User).filter(User.username == username).first()
    if user is None:
        raise UserNotFound(f"User with username {username} does not exist")
    return db_alter_user(username, user.groupid, False, session)


def disable_user(username: str, session: Session) -> User:
    user = session.query(User).filter(User.username == username).first()
    if user is None:
        raise UserNotFound(f"User with username {username} does not exist")
    return db_alter_user(username, user.groupid, True, session)


def db_list_user(username: str, session: Session) -> User:
    user = session.query(User).filter(User.username == username).first()
    return user


def db_get_username(userid: int, session: Session) -> str:
    user = session.query(User).filter(User.userid == userid).first()
    if user is None:
        raise UserNotFound(f"User with userid {userid} does not exist")
    return user.username


def db_get_userid(username: str, session: Session) -> int:
    user = session.query(User).filter(User.username == username).first()
    if user is None:
        raise UserNotFound(f"User with username {username} does not exist")
    return user.userid
