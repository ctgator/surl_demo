import random
import tempfile
import subprocess
from Uploader import upload_a_file
import os


if __name__ == "__main__":
    validUsers = []
    image_dir = "/home/kokomk/Projects/roku/backend/assets/sample_images"   

    for usercounter in range(1, 11):
        username = "user" + "%04d" % usercounter
        password = "pass" + "%04d" % usercounter
        validUsers.append((username, password))

    length = len(validUsers)
    index= 0

    for image in os.listdir(image_dir):
        if image.endswith(".JPG"):
            image_path = os.path.join(image_dir, image)
            username, password = validUsers[index % length]
            upload_a_file(username, password, image_path)
            print(f"Index: {index} / User: {username}")
            index += 1