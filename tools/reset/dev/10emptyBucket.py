import boto3

s3 = boto3.client('s3')
bucket_name = 'roback-dev-bucket-3d447d0'

def empty_bucket(bucket_name):
    # List all objects in the bucket
    paginator = s3.get_paginator('list_objects_v2')
    pages = paginator.paginate(Bucket=bucket_name)

    # Collect keys to delete in batches of up to 1000
    delete_us = {'Objects': []}
    for page in pages:
        for obj in page.get('Contents', []):
            delete_us['Objects'].append({'Key': obj['Key']})

            # If we have 1000 keys, delete them
            if len(delete_us['Objects']) >= 1000:
                s3.delete_objects(Bucket=bucket_name, Delete=delete_us)
                delete_us = {'Objects': []}  # Reset for next batch

    # Delete any remaining objects
    if delete_us['Objects']:
        s3.delete_objects(Bucket=bucket_name, Delete=delete_us)

# Usage
empty_bucket(bucket_name)

