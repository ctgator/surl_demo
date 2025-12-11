import requests
from fastapi import status
import json
import random
import base64

def test_heartbeat():
    response = requests.post(
        "http://localhost:9000/2015-03-31/functions/function/invocations",
        json={
            "resource": "/",
            "path": "/",
            "httpMethod": "GET",
            "requestContext": {},
            "multiValueQueryStringParameters": None
            }
        )
    print(f"Response Status Code: {response.status_code}")
    print(f"Response Content    : {response.json}")
    assert response.status_code == status.HTTP_200_OK   

def test_roImageListDemoAll():
    response = requests.post(
        "http://localhost:9000/2015-03-31/functions/function/invocations",
        json={
            "resource": "/roImageListDemoAll",
            "path": "/roImageListDemoAll",
            "httpMethod": "GET",
            "requestContext": {},
            "multiValueQueryStringParameters": None
            }
        )
    responsejson = response.json()
    print("Length Response JSON : %d" % len(responsejson) )
    print("Length Response body : %d" % len(responsejson["body"]) )
    print("Type Response body : %s" % type(responsejson["body"]) )
    listOfImages = json.loads(responsejson["body"])
    print("Length Of List : %d" % len(listOfImages) )
    assert response.status_code == status.HTTP_200_OK   
    assert len(listOfImages) > 3
    sampleImage = listOfImages[random.randint(0, len(listOfImages)-1)]
    assert sampleImage["contract"] == "NOT USED"

def test_getimageobject():
    # Get the list of images
    response = requests.post(
        "http://localhost:9000/2015-03-31/functions/function/invocations",
        json={
            "resource": "/roImageListDemoAll",
            "path": "/roImageListDemoAll",
            "httpMethod": "GET",
            "requestContext": {},
            "multiValueQueryStringParameters": None,
        }
    )
    responsejson = response.json()
    listOfImages = json.loads(responsejson["body"])
    assert response.status_code == status.HTTP_200_OK
    assert len(listOfImages) > 3

    # Select a random image
    sampleImage = listOfImages[random.randint(0, len(listOfImages) - 1)]

    # Retrieve the image
    response = requests.post(
        "http://localhost:9000/2015-03-31/functions/function/invocations",
        json={
            "resource": "/getimageobject",
            "path": "/getimageobject",
            "httpMethod": "GET",
            "requestContext": {},
            "multiValueQueryStringParameters": {"objid": sampleImage["object_id"]},
        },
    )

    # Parse the response
    responseFromGetJson = json.loads(response.content)
    assert responseFromGetJson["statusCode"] == status.HTTP_200_OK

    # Decode the body if Base64-encoded
    encoded_body = responseFromGetJson["body"]
    try:
        decoded_body = base64.b64decode(encoded_body)
        actual_size = len(decoded_body)
    except Exception:
        # If not Base64-encoded, treat it as raw bytes
        actual_size = len(encoded_body)

    print(f"Expected size: {sampleImage['size']}, Actual size: {actual_size}")
    assert sampleImage["size"] == actual_size

if __name__ == "__main__":
#    test_heartbeat()
#    test_roImageListDemoAll()
    test_getimageobject()
