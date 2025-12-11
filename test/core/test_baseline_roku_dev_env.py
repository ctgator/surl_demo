import requests
import os
from fastapi import status
import tempfile
import subprocess
from roback.appLogging import lgf as flog

def get_headers():
    data = {"username": "user0004", "password": "pass0004"}
    response = requests.post("https://backend.homepy.org/token", data=data)
    print(response.status_code)
    auth_token = response.json()["access_token"]

    headers = {
        "accept": "*/*",
        "Authorization": f"Bearer {auth_token}",
        "content-type": "application/json",
    }
    return headers


def test_heartbeat():
    response = requests.get("http://homepy.org/")
    print(f"Got response from / : {response.status_code}")
    assert response.status_code == status.HTTP_200_OK   


def test_roImageListDemoAll():
    response = requests.get("http://homepy.org/roImageListDemoAll", headers=get_headers())
    print(f"Got response from /roImageListDemoAll : {response.status_code}")
    assert response.status_code == status.HTTP_200_OK   


def test_getimageobject():
    params={"objid": "quarantine/106_0643.JPG.1732648815.171756.jpg"}
    url = "http://homepy.org/getimageobject"
    response = requests.get(url, params=params, headers=get_headers())
    print(f"Got response from /roImageListDemoAll : {response.status_code}")
    assert response.status_code == status.HTTP_200_OK


def test_roundtrip():
    # put a file
    mytempdir = tempfile.TemporaryDirectory()
    testFileFullPath = f"{mytempdir.name}/bigfile"
    command = f"dd if=/dev/urandom of={testFileFullPath} bs=1M count=10"
    subprocess.run(command, shell=True)
    if not os.path.exists(f"{mytempdir.name}/bigfile"):
        flog(f"ERROR - something went wrong with creation of {mytempdir.name}/bigfile")
    auth_header = get_headers()
    flog(f"auth_header = {auth_header}")
    with open(testFileFullPath, "rb") as f:
        response = requests.post(
            "http://homepy.org/uploadfile",
            headers=auth_header,
            files={
                "f": (
                    "bigfile",
                    f,
                    #                    open(f"{mytempdir.name}/", "rb"),
                    "application/octet-stream",
                )
            },
        )
    flog(f"Response from /upload : {response.status_code}")
    assert response.status_code == status.HTTP_200_OK
    # status a file
    json_data = response.json()
    primary_url = response.json()["primary_url"]
    flog(f"primary_url = {primary_url}")
    response = requests.get("http://homepy.org/statusurl", params={"url": primary_url})
    flog(f"Response from /statusurl : {response.status_code}")
    assert response.status_code == status.HTTP_200_OK
    # retrieve a file
    # remove a file