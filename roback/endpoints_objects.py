import os
import shutil
import jwt
import json
import traceback
import tempfile
from starlette.background import BackgroundTasks
from fastapi.encoders import jsonable_encoder
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import select, delete, text
from PIL import Image
import boto3
from botocore.exceptions import ClientError, BotoCoreError

import datetime
from fastapi import (
    Depends,
    APIRouter,
    HTTPException,
    status,
    Body,
    File,
    UploadFile,
    Header,
)

from roback.appconfig import json_secret
from roback.appconfig import ObjectStatus
from roback.database.users import User
from roback.database.storageobjects import StorageObject, StorageObjectOutput_Pydantic
from roback.database.otherobjects import (
    ApiJWT,
    Jwt_Config,
)
from roback.database.storageobjects import StorageObjectInput_Pydantic
from roback.database.otherobjects import ComplexJSONModel

from roback.dependencies import get_current_active_user
from roback.appLogging import lgf as flog
from roback.database.database import get_db
from roback.urlcreation import getPrimaryUrl, getSecondaryUrl
from roback.functions import smsm
from roback.functions import ensure_aws_credentials

router = APIRouter()


@router.get("/statusurl")
async def status_url(
    url: str,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> StorageObjectOutput_Pydantic:
    flog(f"/statusurl call, url = {url}")
    statement = select(StorageObject).where(StorageObject.primary_url == url)
    storageObj = db.execute(statement).scalars().first()
    if storageObj is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Object does not exist"
        )
    else:
        so_return = StorageObjectOutput_Pydantic(**storageObj.__dict__)
        return so_return


@router.get("/statusobject")
async def status_object(
    objectid: str,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    flog(f"/statuobject call, objectid = {objectid}")
    statement = select(StorageObject).where(StorageObject.object_id == objectid)
    storageObj = db.execute(statement).scalars().first()
    if storageObj is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Object does not exist"
        )
    if storageObj is not None:
        return storageObj.object_status


# Initialize boto3 client for S3
s3_client = boto3.client("s3", region_name="us-east-1")

# S3 bucket name and prefix for storage
S3_BUCKET_NAME = "roback-dev-bucket-3d447d0"
S3_PREFIX = "quarantine"  # Folder prefix in the bucket


@router.get("/getSignedUrl")
async def get_signed_url(
    objectid: str,
    db: Session = Depends(get_db),
):
    flog(f"/statuobject call, objectid = {objectid}")
    statement = select(StorageObject).where(StorageObject.object_id == objectid)
    storageObj = db.execute(statement).scalars().first()
    if storageObj is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Object does not exist"
        )
    if storageObj is not None:
        try:
            response = s3_client.generate_presigned_url(
                "get_object",
                # Params={
                #     "Bucket": S3_BUCKET_NAME,
                #     "Key": storageObj.object_id,
                #     "ResponseContentType": "image/jpeg",
                #     "ResponseContentDisposition": "inline",
                #     "ResponseCacheControl": "max-age=86400, public",
                #     "ResponseContentLanguage": "en",
                # },
                Params={
                    "Bucket": S3_BUCKET_NAME,
                    "Key": storageObj.object_id,
                },
                ExpiresIn=3600,
            )
            return response
        except ClientError as e:
            flog(f"ClientError: {e}")
            return None


@router.get("/roImageListDemoAll")
async def get_roImageListDemoAll(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_active_user),
) -> list:
    statement = select(StorageObject).limit(100)

    retval = db.execute(statement).scalars().all()

    if len(retval) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Empty Object List"
        )
    return jsonable_encoder(retval)


@router.get("/objectlist")
async def get_objectlist(
    owner_id: int,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> list:
    flog(f"/objectlist call, ownerid = {owner_id}")
    statement = select(StorageObject).where(StorageObject.owner_id == owner_id)

    retval = db.execute(statement).scalars().all()

    flog(f"retval = {retval}")

    if len(retval) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Empty Object List"
        )
    return jsonable_encoder(retval)


@router.post("/uploadfile")
async def upload_file(
    f: UploadFile = File(...),
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> dict:
    timestamp = datetime.datetime.now().timestamp()
    target_filename = f"{f.filename}.{timestamp}.jpg"
    # Construct the S3 object key (path within the bucket)
    s3_key = f"{S3_PREFIX}/{target_filename}"

    file_content = await f.read()

    # Upload the file to S3
    try:
        s3_client.put_object(
            Bucket=S3_BUCKET_NAME,
            Key=s3_key,
            Body=file_content,
            ContentType=f.content_type,
        )
    except Exception as e:
        print("An error occurred:", str(e))  # Print the error message
        print("Exception type:", type(e).__name__)  # Print the exception type
        print("Detailed traceback:")
        traceback.print_exc()  # Print the full traceback to understand where the error happened

    #    except (BotoCoreError, ClientError) as e:
    #        raise HTTPException(
    #            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    #            detail=f"Failed to upload file to S3: {e}"
    #        )

    fn = f.filename
    s3_url = f"{S3_BUCKET_NAME}.s3.us-east-1.amazonaws.com/{s3_key}"
    datadict = {
        "object_id": s3_key,
        "filename": fn,
        "size": f.size,
        "owner_id": user.userid,
        "q_location": s3_url,
        "primary_url": getPrimaryUrl(),
        "secondary_url": getSecondaryUrl(db),
        "object_status": int(ObjectStatus.EMPTY_OBJECT),
        "contract": "NOT USED",
    }
    newSO = StorageObjectInput_Pydantic.model_validate(datadict)
    smsm(newSO.model_dump_json())
    storage_object = StorageObject()
    storage_object.fill_fields(datadict)
    flog(f"storage object: {storage_object}")

    try:
        db.add(storage_object)
        db.commit()
        db.refresh(storage_object)
    except Exception as e:
        flog(f"Database Insertion Exception: {e}")

    returnUrls = {
        "primary_url": newSO.primary_url,
        "secondary_url": newSO.secondary_url,
    }

    flog(f"returnUrls = {returnUrls}")

    flog(
        f'/upload_file call, filename = {fn}, ownerid = {user.userid}, url = {returnUrls["primary_url"]}'
    )
    return returnUrls


def remove_file(path: str) -> None:
    os.unlink(path)


@router.get("/getimageobject", response_class=FileResponse)
async def get_data_object(
    objid: str,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> FileResponse:
    statement = select(StorageObject).where(StorageObject.object_id == objid)
    try:
        storageObj = db.execute(statement).scalars().first()
    except Exception as e:
        flog(f"get_data_object - exception: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bad Usage: missing url...",
        )
    flog(f"/getimageobject - found object: {storageObj}")
    if storageObj is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Object does not exist"
        )
    flog(f"storageObj.q_location                = {storageObj.q_location}")
    flog("type(storageObj.q_location)           = %s" % type(storageObj.q_location))
    flog(f"requested storageObj size (obj)      = {storageObj.size}")
    flog("type(requested storageObj size (obj)) = %s" % type(storageObj.size))

    try:
        fd, temp_file_name = tempfile.mkstemp()
        temp_file_obj = os.fdopen(fd, "wb")
        ensure_aws_credentials()
        s3_client.download_fileobj(S3_BUCKET_NAME, storageObj.object_id, temp_file_obj)
        temp_file_obj.flush()
        temp_file_obj.seek(0)
        backgroundtasks = BackgroundTasks()
        backgroundtasks.add_task(remove_file, temp_file_name)
        return FileResponse(temp_file_name, media_type="image/jpeg")
    except s3_client.exceptions.NoSuchKey:
        raise HTTPException(status_code=404, detail="File not found in S3")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")

@router.get("/getscaledimage", response_class=FileResponse)
async def get_scaled_image(
    objid: str,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> FileResponse:
    statement = select(StorageObject).where(StorageObject.object_id == objid)
    try:
        storageObj = db.execute(statement).scalars().first()
    except Exception as e:
        flog(f"get_scaled_image - exception: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bad Usage: missing url...",
        )
    
    if storageObj is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Object does not exist"
        )
    
    try:
        fd, temp_file_name = tempfile.mkstemp(suffix=".jpg")
        temp_file_obj = os.fdopen(fd, "wb")
        ensure_aws_credentials()
        s3_client.download_fileobj(S3_BUCKET_NAME, storageObj.object_id, temp_file_obj)
        temp_file_obj.flush()
        temp_file_obj.close()
        
        # Open the image and scale it to HD resolution (1280x720)
        with Image.open(temp_file_name) as img:
            img = img.convert("RGB")  # Ensure it's in RGB mode
            
            # Get the original dimensions
            orig_width, orig_height = img.size
            max_width, max_height = 1280, 720
            
            # Calculate the new dimensions while maintaining aspect ratio
            ratio = min(max_width / orig_width, max_height / orig_height)
            new_width = int(orig_width * ratio)
            new_height = int(orig_height * ratio)
            
            img = img.resize((new_width, new_height), Image.LANCZOS)
            
            scaled_fd, scaled_temp_file = tempfile.mkstemp(suffix=".jpg")
            with os.fdopen(scaled_fd, "wb") as scaled_file:
                img.save(scaled_file, format="JPEG")
        
        backgroundtasks = BackgroundTasks()
        backgroundtasks.add_task(remove_file, temp_file_name)
        backgroundtasks.add_task(remove_file, scaled_temp_file)
        
        return FileResponse(scaled_temp_file, media_type="image/jpeg")
    
    except s3_client.exceptions.NoSuchKey:
        raise HTTPException(status_code=404, detail="File not found in S3")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")


@router.get("/getscaledimageparams", response_class=FileResponse)
async def get_scaled_image(
    objid: str,
    width: int,
    height: int,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> FileResponse:
    statement = select(StorageObject).where(StorageObject.object_id == objid)
    try:
        storageObj = db.execute(statement).scalars().first()
    except Exception as e:
        flog(f"get_scaled_image - exception: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bad Usage: missing url...",
        )
    
    if storageObj is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Object does not exist"
        )
    
    try:
        fd, temp_file_name = tempfile.mkstemp(suffix=".jpg")
        temp_file_obj = os.fdopen(fd, "wb")
        ensure_aws_credentials()
        s3_client.download_fileobj(S3_BUCKET_NAME, storageObj.object_id, temp_file_obj)
        temp_file_obj.flush()
        temp_file_obj.close()
        
        # Open the image and scale it to HD resolution (1280x720)
        with Image.open(temp_file_name) as img:
            img = img.convert("RGB")  # Ensure it's in RGB mode
            
            # Get the original dimensions
            orig_width, orig_height = img.size
            max_width, max_height = width, height
            
            # Calculate the new dimensions while maintaining aspect ratio
            ratio = min(max_width / orig_width, max_height / orig_height)
            new_width = int(orig_width * ratio)
            new_height = int(orig_height * ratio)
            
            img = img.resize((new_width, new_height), Image.LANCZOS)
            
            scaled_fd, scaled_temp_file = tempfile.mkstemp(suffix=".jpg")
            with os.fdopen(scaled_fd, "wb") as scaled_file:
                img.save(scaled_file, format="JPEG")
        
        backgroundtasks = BackgroundTasks()
        backgroundtasks.add_task(remove_file, temp_file_name)
        backgroundtasks.add_task(remove_file, scaled_temp_file)
        
        return FileResponse(scaled_temp_file, media_type="image/jpeg")
    
    except s3_client.exceptions.NoSuchKey:
        raise HTTPException(status_code=404, detail="File not found in S3")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")


@router.get("/removeobject")
async def remove_object(
    objectid: str,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    flog(f"/removeobject call, objectid = {objectid}")
    statement = select(StorageObject).where(StorageObject.object_id == objectid)
    storageObj = db.execute(statement).scalars().first()
    if storageObj is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Object does not exist"
        )
    else:
        statement = delete(StorageObject).where(StorageObject.object_id == objectid)
        returnvalue = db.execute(statement)
        assert returnvalue.rowcount == 1
        flog(f"{returnvalue.rowcount} rows deleted")
        bucket_name= S3_BUCKET_NAME
        object_key = storageObj.object_id
        response= s3_client.delete_object(Bucket=bucket_name, Key=object_key)
        flog(f"response = {response}")
        return returnvalue.rowcount