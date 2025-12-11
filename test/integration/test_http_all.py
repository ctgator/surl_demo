import pytest
import warnings
import os
import tempfile
import subprocess
import requests
import json
from fastapi import status
from fastapi.testclient import TestClient
from roback.database.storageobjects import StorageObjectOutput_Pydantic

import logging
import logging.config
from roback.appLogging import setupLogging
from roback.appLogging import lgf as flog

from roback.main import main_app

test_http_all_log = logging.getLogger(__name__)

with warnings.catch_warnings():
    warnings.filterwarnings("ignore", category=DeprecationWarning)
    from passlib.hash import bcrypt

setupLogging()

client = TestClient(main_app)

def get_auth_header() -> dict:
    # get an access token for a fixed user id = 50.
    data = {"username": "user0002", "password": "pass0002"}
    response = client.post("https://localhost:5000/token", data=data)

    access_token = response.json()["access_token"]

    headers = {
        #        "accept": "*/*",
        "Authorization": f"Bearer {access_token}",
        #    "content-type": "application/json",
    }
    return headers

def get_headers():
    data = {"username": "user0004", "password": "pass0004"}
    response = client.post("https://localhost:5000/token", data=data)
    print(response.status_code)
    auth_token = response.json()["access_token"]

    headers = {
        "accept": "*/*",
        "Authorization": f"Bearer {auth_token}",
        "content-type": "application/json",
    }
    return headers


def test_items_noauth():
    headers = {"accept": "*/*", "content-type": "application/json"}
    response = client.get("/items", headers=headers)
    flog(f"Got response from /items : {response.json()}")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_items_withauth():
    response = client.get("/items", headers=get_headers())
    flog(f"Got response from /items : {response.json()}")
    assert response.status_code == status.HTTP_200_OK


def test_items_withbadauth():
    headers = {"accept": "*/*", "content-type": "application/json"}
    response = client.get("/items", headers=headers)
    flog("Got response from /items : {response.json()}")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.filterwarnings("ignore::DeprecationWarning")
def test_uploadfile_with_auth():
    mytempdir = tempfile.TemporaryDirectory()
    testFileFullPath = f"{mytempdir.name}/bigfile"
    command = f"dd if=/dev/urandom of={testFileFullPath} bs=1M count=10"
    subprocess.run(command, shell=True)
    if not os.path.exists(f"{mytempdir.name}/bigfile"):
        flog(f"ERROR - something went wrong with creation of {mytempdir.name}/bigfile")
    auth_header = get_auth_header()
    if __debug__:
        flog(f"auth_header = {auth_header}")
    new_header = {}
    new_header.update(auth_header)
    flog(f"new header = {new_header}")
    with open(testFileFullPath, "rb") as f:
        response = client.post(
            "/uploadfile",
            headers=new_header,
            files={
                "f": (
                    "bigfile",
                    f,
                    #                    open(f"{mytempdir.name}/", "rb"),
                    "application/octet-stream",
                )
            },
        )
    flog(f"Response from /upload : {response.json()}")
    assert response.status_code == status.HTTP_200_OK


@pytest.mark.filterwarnings("ignore::DeprecationWarning")
def test_objectList():
    params = {"owner_id": 2}
    response = client.get(
        "/objectlist",
        params=params,
        headers=get_auth_header(),
    )
    flog(f"Response from /objectlist : {response.json()}")
    assert response.json()[0]["owner_id"] == 2
    assert len(response.json()) > 1
    assert response.status_code == status.HTTP_200_OK


@pytest.mark.filterwarnings("ignore::DeprecationWarning")
def test_status():
    params = {"owner_id": 2}
    response = client.get(
        "/objectlist",
        params=params,
        headers=get_auth_header(),
    )
    flog(f"Got a list of {len(response.json())} objects in from /objectlist")
    params = {"objectid": response.json()[0]["object_id"]}
    response = client.get(
        "/statusobject",
        params=params,
        headers=get_auth_header(),
    )
    flog(f"Response from /status : {response.json()}")
    assert response.status_code == status.HTTP_200_OK


def test_uploadfile_with_noauth():
    mytempdir = tempfile.TemporaryDirectory()
    command = f"dd if=/dev/urandom of={mytempdir.name}/bigfile bs=1M count=10"
    subprocess.run(command, shell=True, check=True)

    response = client.post(
        "/uploadfile",
        files={
            "f": (
                "bigfile",
                open(f"{mytempdir.name}/bigfile", "rb"),
                "application/octet-stream",
            )
        },
    )
    flog(f"Response from /upload : {response.json()}")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_authentication():
    response = client.post(
        "/token",
        data={"username": "user0005", "password": "pass0005"},  # correct password
    )
    flog(f"Response from /token : {response.json()}")
    assert response.status_code == status.HTTP_200_OK


def test_authentication_disabled_user():
    response = client.post(
        "/setdisableuser",
        headers=get_headers(),
        params={"username": "user0008", "disabled": True},
    )
    assert response.status_code == status.HTTP_200_OK
    response = client.get(
        "/getuserbyusername", headers=get_headers(), params={"username": "user0008"}
    )
    flog(f"Response from /getuser : {response.json()}")
    assert response.json()["disabled"] is True

    # The good part...
    response = client.post(
        "/token",
        data={"username": "user0008", "password": "pass0008"},  # correct password
    )
    flog(f"Got response from /token : {response.json()}")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    # End good part.

    response = client.post(
        "/setdisableuser",
        headers=get_headers(),
        params={"username": "user0008", "disabled": False},
    )
    assert response.status_code == status.HTTP_200_OK
    response = client.get(
        "/getuserbyusername", headers=get_headers(), params={"username": "user0008"}
    )
    flog(f"Response from /getuser : {response.json()}")
    assert response.json()["disabled"] is False

    response = client.post(
        "/token",
        data={"username": "user0008", "password": "pass0008"},  # correct password
    )
    flog(f"Got response from /token : {response.json()}")
    assert response.status_code == status.HTTP_200_OK


def test_authentication_badpassword():
    response = client.post(
        "/token",
        data={"username": "user0006", "password": "pass0007"},  # incorrect password
    )
    flog(f"Got response from /token : {response.json()}")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_adduser(username: str = "Curly", password: str = "Moe"):
    response = client.post(
        "/adduser",
        headers=get_headers(),
        params={"username": username, "password": bcrypt.hash(password)},
    )
    assert response.status_code == status.HTTP_201_CREATED
    flog(f"Response from /adduser : {response.json()}")

    flog(f"removing test user  : {username}")
    response = client.post(
        "/rmuser", headers=get_headers(), params={"username": username}
    )
    assert response.status_code == status.HTTP_200_OK


def test_adduser_existing():
    response = client.post(
        "/adduser",
        headers=get_headers(),
        params={"username": "aaa", "password": "rememberpasswordlenreq"},
    )
    response = client.post(
        "/adduser",
        headers=get_headers(),
        params={"username": "aaa", "password": "rememberpasswordlenreq"},
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    response = client.post("/rmuser", headers=get_headers(), params={"username": "aaa"})
    assert response.status_code == status.HTTP_200_OK


def test_getuserbyuserid():
    response = client.get(
        "/getuserbyuserid", headers=get_headers(), params={"userid": 3}
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["username"] == "user0003"
    assert response.json()["userid"] == 3


def test_getuserbyusername():
    response = client.get(
        "/getuserbyusername", headers=get_headers(), params={"username": "user0004"}
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["username"] == "user0004"
    assert response.json()["userid"] == 4
    assert response.json()["groupid"] == 1


def test_rmuser():
    # first blindly delete our test user in case it was left lying around...
    response = client.post(
        "/rmuser", headers=get_headers(), params={"username": "test_rmuser"}
    )
    # then add a user that we can deliete - then remove it.
    response = client.post(
        "/adduser",
        headers=get_headers(),
        params={"username": "test_rmuser", "password": "skylark000"},
    )
    assert response.status_code == status.HTTP_201_CREATED
    response = client.post(
        "/rmuser", headers=get_headers(), params={"username": "test_rmuser"}
    )
    # produce_event_queue_entry(f"Response from /users : {response.json()}")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["username"] == "test_rmuser"
    assert response.json()["disabled"] is False  # this is the default


def test_rmuser_nonexisting():
    response = client.post("/rmuser", headers=get_headers(), params={"username": "ddd"})
    # produce_event_queue_entry(f"Response from /users : {response.json()}")
    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_setdisableuser():
    response = client.post(
        "/setdisableuser",
        headers=get_headers(),
        params={"username": "user0008", "disabled": True},
    )
    assert response.status_code == status.HTTP_200_OK
    response = client.get(
        "/getuserbyusername", headers=get_headers(), params={"username": "user0008"}
    )
    flog(f"Response from /getuser : {response.json()}")
    assert response.json()["disabled"] is True

    response = client.post(
        "/setdisableuser",
        headers=get_headers(),
        params={"username": "user0008", "disabled": False},
    )
    assert response.status_code == status.HTTP_200_OK
    response = client.get(
        "/getuserbyusername", headers=get_headers(), params={"username": "user0008"}
    )
    flog(f"Response from /getuser : {response.json()}")
    assert response.json()["disabled"] is False


def test_download_file():
    params = {"owner_id": 2}
    response = client.get(
        "/objectlist",
        params=params,
        headers=get_auth_header(),
    )
    flog(f"Response from /objectlist : {response.json()}")
    assert response.status_code == status.HTTP_200_OK
    random_object = response.json()[0]
    storageObject = random_object
    if storageObject is None:
        flog("No objects in the list")
        return
    so = StorageObjectOutput_Pydantic(**storageObject)
    target_url = so.object_id
    source_obj_size = so.size
    flog(f"target_url = {target_url}")
    response = client.get(
        "/getimageobject", headers=get_auth_header(), params={"objid": target_url}
    )
    flog(f"Response from call to /getdataobject : {response}, {type(response)}")
    assert response.status_code == status.HTTP_200_OK


if __name__ == "__main__":
    test_items_noauth()
