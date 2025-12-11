from fastapi import Depends, status, HTTPException
from typing import Annotated
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.orm import Session
import jwt
import datetime

from roback.appconfig import pwd_context_config
from roback.appconfig import json_secret
from roback.database.database import get_db
from roback.database.users import UserOutput_Pydantic, UserDB_Pydantic
from roback.database.otherobjects import Jwt_Config
from roback.database.users import User

# Interesting hack to suppress the DeprecationWarning from bcrypt.
import warnings

with warnings.catch_warnings():
    warnings.filterwarnings("ignore", category=DeprecationWarning)
    from passlib.context import CryptContext


# Set up OAuth2 context to support authentication
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


# Set cryptographic context for password hashing
pwd_context = CryptContext(
    schemes=pwd_context_config.get("schemes"),
    deprecated=pwd_context_config.get("deprecated"),
)


async def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)  # type: ignore
) -> UserOutput_Pydantic:
    try:
        audience = str(Jwt_Config.token_audience)
        token_contents = jwt.decode(
            token,
            json_secret,
            audience=audience,
            algorithms=[
                "HS256",
            ],
        )
        payload = token_contents.get("userobj")

        # user = db.query(User).filter(User.id == payload.get("id")).first()
        statement = select(User).where(User.groupid == payload.get("groupid"))
        user = db.execute(statement).scalars().first()
        _ = user  # this is a hack and should be investigated.  Flake8

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=e.__cause__,
            headers={"WWW-Authenticate": "Bearer"},
        ) from e

    return UserOutput_Pydantic.model_validate(payload)


async def get_current_active_user(
    current_user: Annotated[UserDB_Pydantic, Depends(get_current_user)]
) -> UserDB_Pydantic:
    if current_user.disabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user"
        )
    return current_user


def get_user_by_username(db, username: str) -> User:
    statement = select(User).where(User.username == username)
    return db.execute(statement).scalars().first()


def verify_password(plain_password, hashed_password) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


async def authenticate_user(db, username: str, password: str) -> User | None:
    user = get_user_by_username(db, username)
    if not user:
        return None
    if user.disabled:
        return None
    if not verify_password(password, user.password_hash):
        return None
    # Must me a valid user...
    # Update user's last_login field...
    user.last_login = str(datetime.datetime.now(datetime.timezone.utc).isoformat())
    try:
        db.commit()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=e.__cause__
        ) from e  # type: ignore
    return user
