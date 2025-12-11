from sqlalchemy import (
    Column,
    Integer,
    String,
)
from sqlalchemy import select, delete
from datetime import datetime, timezone, timedelta
from pydantic import BaseModel, Json, field_validator
from typing import Dict, Any, Optional
import json
import jwt

from roback.appconfig import json_secret
from roback.database.database import Base


class NLurls(Base):
    __tablename__ = "nlurls"
    id = Column(Integer, index=True, autoincrement=True)
    url = Column(String, primary_key=True, unique=True, index=True)


class URLStack:
    def __init__(self, db):
        self.session = db

    def push_url(self, url):
        item = NLurls()
        item.url = url
        self.session.add(item)
        self.session.commit()

    def pop_url(self):
        item = self.session.query(NLurls).first()
        if item:
            statement = delete(NLurls).where(NLurls.id == item.id)
            self.session.execute(statement)
            self.session.commit()
            return item.url
        else:
            return None

    def peek(self):
        statement = select(NLurls).first()
        item = self.session.execute(statement)
        if item:
            return item.url
        else:
            return None

    def is_empty(self):
        self.session.execute("SELECT COUNT(*) FROM stack")
        count = self.session.fetchone()[0]
        return count == 0


class Jwt_Config(object):
    token_expiry_minutes = 30
    token_expiry_minutes_api = 3
    token_issuer = "SURL"
    token_audience = "SURL"


class AuthJWT(object):
    def __init__(self, userObj):
        self.userobj = userObj
        self.iss = Jwt_Config.token_issuer
        self.aud = Jwt_Config.token_audience
        self.exp = None
        self.nbf = None
        self.iat = None
        self.jti = None
        self.token_type = "bearer"

    def _dict(self) -> dict:
        return {
            "userobj": self.userobj,
            "iss": self.iss,
            "aud": self.aud,
            "exp": self.exp,
            "nbf": self.nbf,
            "iat": self.iat,
            "jti": self.jti,
        }


class ApiJWT(object):
    def __init__(self, userObj):
        self.userobj = userObj
        self.iss = Jwt_Config.token_issuer
        self.aud = Jwt_Config.token_audience
        self.exp = None
        self.nbf = None
        self.iat = None
        self.jti = None
        self.token_type = "bearer"
        self.ruleset = None

    def _dict(self) -> dict:
        return {
            "userobj": self.userobj,
            "iss": self.iss,
            "aud": self.aud,
            "exp": self.exp,
            "nbf": self.nbf,
            "iat": self.iat,
            "jti": self.jti,
        }


class StorageRequestJWT(object):
    def __init__(self, ruleset: str):
        self.ruleset = (
            ruleset  # ruleset here should be a string - output of json.dumps()
        )


class Ruleset(object):
    def __init__(self):
        self.usernamelist = []
        self.share_start = datetime.now(timezone.utc)
        self.share_end = datetime.now(timezone.utc) + timedelta(days=30)

    def encode(self) -> str:
        return jwt.encode(self.__dict__, json_secret, algorithm="HS256")

    def decode(self, token: str) -> dict:
        return jwt.decode(token, json_secret, algorithms=["HS256"])


DefaultRuleset = Ruleset()


class StorageRequest(BaseModel):
    ruleset: Json


class ComplexJSONModel(BaseModel):
    json_string: str
    parsed_json: Optional[Dict[str, Any]] = None

    @field_validator("parsed_json")
    def parse_json(cls, value, values):
        if "json_string" in values:
            try:
                return json.loads(values["json_string"])
            except json.JSONDecodeError as e:
                raise ValueError(f"Invalid JSON structure: {e}")
        return value

    @field_validator("json_string")
    def validate_json_structure(cls, value):
        try:
            json.loads(value)
            # Here you can add more complex validation logic if needed
            # For example, checking for specific keys or value types
            return value
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON structure: {e}")

    def dict(self, **kwargs):
        data = super().model_dump(**kwargs)
        data["parsed_json"] = self.parsed_json
        return data

    def json(self, **kwargs):
        return json.dumps(self.dict(**kwargs))
