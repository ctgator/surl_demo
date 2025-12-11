import requests  # type: ignore
import os
import sys

if not sys.warnoptions:
    import warnings

    warnings.simplefilter("ignore")


# Login, receive Auth JW
def upload_a_file(username: str, password: str, filename: str):
    data = {"username": username, "password": password}
    response = requests.post("https://backend.homepy.org/token", data=data, verify=False)

    access_token = response.json()["access_token"]

    if not response.status_code == 200:
        raise Exception(
            f"Authentication error in upload_a_file - Upload failed with status code {response.status_code}"
        )

    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {access_token}",
    }

    response = requests.post(
        "https://backend.homepy.org/uploadfile",
        files={
            "f": (
                os.path.split(filename)[1],
                open(filename, "rb"),
                "application/octet-stream",
            ),
        },
        headers=headers,
        verify=False,
    )


if __name__ == "__main__":
    sample_data_dir = "/home/kokomk/Projects/roku/backend/assets/sample_images"   
    testfile = sample_data_dir + "/106_0646.JPG"
    upload_a_file("user0004", "pass0004", testfile)
