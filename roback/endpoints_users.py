import jwt
import uuid
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from roback.database.users import db_add_user, db_list_user

from typing import Annotated
import datetime
from fastapi import (
    Depends,
    APIRouter,
    HTTPException,
    status,
)

# Interesting hack to suppress the DeprecationWarning from bcrypt.
import warnings

with warnings.catch_warnings():
    warnings.filterwarnings("ignore", category=DeprecationWarning)
    from passlib.hash import bcrypt

from roback.database.database import get_db
from roback.appconfig import json_secret
from roback.appconfig import surl_valid_user_groups
from roback.database.users import User
from roback.database.otherobjects import (
    Jwt_Config,
    AuthJWT,
)
from roback.database.users import (
    UserOutput_Pydantic,
    UserDB_Pydantic,
)
from roback.dependencies import (
    get_current_active_user,
    authenticate_user,
)

from roback.appLogging import lgf as flog

# endpoints_users_log = logging.getLogger(__name__)
# flog("Message from test logging configuration")

router = APIRouter()


@router.get("/")
async def heartbeat() -> dict:
    flog('Unauthenticdated call to the root node "/"')
    return {
        "Status": "ok!",
    }


@router.get("/items")
async def read_items(user: User = Depends(get_current_active_user)) -> dict:
    flog(f"/items called, user = {user}")
    return {
        "User ID": user.userid,
        "username": user.username,
    }


@router.get("/getuserbyuserid", status_code=status.HTTP_200_OK)
async def getuserbyuserid(
    userid: int,
    db: Session = Depends(get_db),
    user: UserDB_Pydantic = Depends(get_current_active_user),
) -> UserOutput_Pydantic:
    existing_user = db.query(User).filter(User.userid == userid).first()
    flog(f"/getuserbyuserid called, user = {user}")
    if existing_user is not None:
        validation_response = UserOutput_Pydantic(**existing_user.__dict__)
        return validation_response
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bad Usage: user ID not found...",
        )


@router.get("/getuserbyusername", status_code=status.HTTP_200_OK)
async def getuserbyusername(
    username: str,
    db: Session = Depends(get_db),
    user: UserDB_Pydantic = Depends(get_current_active_user),
) -> UserOutput_Pydantic:
    existing_user = db.query(User).filter(User.username == username).first()
    flog(f"/getuserbyusername called, user = {user}")
    if existing_user is not None:
        validation_response = UserOutput_Pydantic(**existing_user.__dict__)
        return validation_response
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bad Usage: username not found...",
        )


@router.post("/adduser", status_code=status.HTTP_201_CREATED)
async def add_user(
    username: str,
    password: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_active_user),
) -> UserOutput_Pydantic:
    # check for existing user
    existing_user = db_list_user(username, db)
    if __debug__:
        flog(f"/adduser called, username = {username}")
    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="User already exists"
        )
    ##
    # Enforce any requrements for username and password.
    # These scalar values could be moved to constants or configuration.
    ##
    if len(username) < 3 or len(password) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username must be at least 3 characters and password must be at least 8 characters",
        )
    if len(username) > 32 or len(password) > 128:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username must be less than 32 characters and password must be less than 128 characters",
        )
    hashed_password = bcrypt.hash(password)

    new_user = db_add_user(
        username, surl_valid_user_groups["user"], hashed_password, False, db
    )
    # This time around the user should exist...
    existing_user = db_list_user(new_user.username, db)
    parsed_data = UserOutput_Pydantic(**existing_user.__dict__)
    return parsed_data


@router.post("/rmuser", status_code=status.HTTP_200_OK)
async def rm_user(
    username: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_active_user),
) -> UserOutput_Pydantic:
    existing_user = db_list_user(username, db)
    if existing_user is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="User does not exist"
        )
    if __debug__:
        flog(f"/rmuser called, user = {existing_user}")
    db.delete(existing_user)
    db.commit()
    flog(f"User Removed : {user.username}")
    if __debug__:
        flog(f"/rmuser db.commit() just called, user = {existing_user}")
    validation_response = UserOutput_Pydantic(**existing_user.__dict__)
    #    validation_response.model_validate(existing_user)
    return validation_response


@router.post("/setdisableuser", response_model=UserDB_Pydantic)
async def disable_user(
    username: str,
    disabled: bool,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_active_user),
) -> UserOutput_Pydantic | None:
    existing_user = db_list_user(username, db)
    if existing_user is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="User does not exist"
        )
    if existing_user is not None:
        existing_user.disabled = disabled
    db.commit()
    flog(f"User Disabled : username {user.username} set to {disabled}")
    # set_user_disabled(disabled, existing_user)
    if __debug__:
        flog(f"/setdisableuser called, user = {existing_user}")
    validation_model = UserOutput_Pydantic(
        userid=int(existing_user.userid) if existing_user is not None else 0,
        groupid=int(existing_user.groupid) if existing_user is not None else 0,
        username=str(existing_user.username) if existing_user is not None else "",
        disabled=existing_user.disabled if existing_user is not None else False,
        last_login=existing_user.last_login if existing_user is not None else None,
    )
    return validation_model


@router.post("/token")
async def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Session = Depends(get_db),
):
    user = await authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    flog(f"User Logged In : {user.username}")
    flog(f"user = {user.__repr__}")
    user_obj = UserOutput_Pydantic.model_validate(user.__dict__)

    flog(f"/token called, user {user_obj.username} is about to get a token")

    token = AuthJWT(user_obj.__dict__)
    token.jti = str(uuid.uuid4())
    token.iat = datetime.datetime.now(datetime.timezone.utc)
    token.nbf = datetime.datetime.now(datetime.timezone.utc)
    token.exp = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(
        minutes=Jwt_Config.token_expiry_minutes
    )
    ret_token = jwt.encode(token.__dict__, json_secret, algorithm="HS256")

    return {"access_token": ret_token, "token_type": token.token_type}
