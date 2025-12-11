import os
from roback.appLogging import lgf
from roback.database.otherobjects import URLStack
from uuid import uuid4


def smsm(msg):
    lgf("smsm called with msg: {}".format(msg))


def getObjectID() -> str:
    return uuid4().hex


def getPrimaryUrl() -> str:
    return uuid4().hex


def getSecondaryUrl(db) -> str:
    urlstack = URLStack(db)

    url = urlstack.pop_url()
    if url is None:
        raise Exception("No URLs left in the URL stack")
    return url

def ensure_aws_credentials():
    if not os.getenv("AWS_ACCESS_KEY_ID") or not os.getenv("AWS_SECRET_ACCESS_KEY"):
        raise EnvironmentError("AWS credentials are missing. Please set them before making the call.")

