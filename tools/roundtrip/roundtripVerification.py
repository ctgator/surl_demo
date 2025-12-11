import subprocess
import tempfile
import os
import sys
import requests  # type: ignore

import warnings

warnings.filterwarnings("ignore")  # to suppress SSL warnings

"""
    A test of storage and retrieval of a StorageObject

    Arguments:
    numFiles: int # number of files to send (iterations)
    sendusername: str
    sendpassword: str
    retrieveusername: str
    retrievepassword: str
    filesize: int
"""


def get_auth_header():
    # get an access token for a fixed user id = 50.
    data = {"username": "user0010", "password": "pass0010"}
    response = requests.post("https://localhost:5000/token", data=data, verify=False)

    access_token = response.json()["access_token"]
    headers = {
        #        "accept": "*/*",
        "Authorization": f"Bearer {access_token}",
        #    "content-type": "application/json",
    }
    return headers


def createfile(filename: str, filesize: int) -> int:
    count = 10
    bs = int(filesize / count)
    command = f"dd if=/dev/random of={filename} bs={bs} count={count}"
    response = subprocess.run(
        command, shell=True, check=True, stderr=subprocess.DEVNULL
    )
    return response.returncode


def uploadfile(username: str, password: str, filename: str) -> int:

    headers = get_auth_header()
    with open(filename, "rb") as f:
        response = requests.post(
            "https://localhost:5000/uploadfile",
            files={
                "f": (
                    "bigfile",
                    f,
                    "application/octet-stream",
                )
            },
            headers=headers,
            verify=False,
        )
    return response


def downloadfile(username: str, password: str, objecturl: str) -> str:
    headers = get_auth_header()
    response = requests.get(
        "https://localhost:5000/getdataobject",
        headers=headers,
        params={"url": objecturl},
        verify=False,
    )
    return response


def compare_contents(file_path, variable):
    # Read the contents of the file
    with open(file_path, "rb") as file:
        file_contents = file.read()
    # Compare file contents to the variable
    return file_contents == variable


def print_line(label, param, total_width=60):
    screen = sys.stdout
    param_str = str(param)
    # Convert the second parameter to string if it's not already
    # Calculate the space available for right-justification
    remaining_width = total_width - len(label)
    # Format the output string with the second parameter right-justified
    output = f"{label}{param_str:>{remaining_width}}"
    screen.write(output + "\n")


def main():
    testfilename = "TestFile.txt"
    tempdir = tempfile.TemporaryDirectory()
    fullpath = os.path.join(tempdir.name, testfilename)

    createfile_response = createfile(fullpath, 12345678)
    print_line("createfile_response: ", createfile_response)
    print_line("fullpath: ", fullpath)
    print_line("uploaded file size: ", os.path.getsize(fullpath))

    uploadfile_response = uploadfile("user0010", "pass0010", fullpath)
    print_line("uploadfile_response: ", uploadfile_response)

    primaryurl = uploadfile_response.json()["primary_url"]
    print_line("primaryurl: ", primaryurl)
    secondaryurl = uploadfile_response.json()["secondary_url"]
    print_line("secondaryurl: ", secondaryurl)

    downloadfile_response = downloadfile("user0010", "pass0010", primaryurl)
    print_line("downloadfile_response: ", downloadfile_response)
    filecontents = downloadfile_response.content
    print_line("downloaded file size: ", len(filecontents))

    if compare_contents(fullpath, filecontents):
        print_line("file contents match", True)
    else:
        print_line("file contents match", False)


if __name__ == "__main__":
    main()
