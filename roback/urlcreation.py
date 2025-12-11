from roback.database.otherobjects import URLStack
from uuid import uuid4


def getPrimaryUrl() -> str:
    return uuid4().hex


def getSecondaryUrl(db) -> str:
    urlstack = URLStack(db)

    url = urlstack.pop_url()
    if url is None:
        raise Exception("No URLs left in the URL stack")
    return url
