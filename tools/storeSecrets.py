import boto3
from botocore.exceptions import ClientError

def create_secret(secret_name, secret_value, region_name="us-east-1"):

    client = boto3.client("secretsmanager", region_name=region_name)

    try:
        response = client.put_secret_value(
            SecretId=secret_name,
            SecretString=secret_value
        )
        print(f"Secret {secret_name} updated successfully.")
        return response
    except ClientError as e:
        print(f"Error updating secret {secret_name}: {e}")
        return None

# Example usage
if __name__ == "__main__":
    secrets='{"AWS_SECRET_ACCESS_KEY":"xxxxxxxxxxxxxxxxxxxxxxxxxxxxx","AWS_ACCESS_KEY_ID":"xxxxxxxxxxxxxxxxxx","AWS_ACCOUNT":"xxxxxxxxxxxxxxxxx","RDS_DATABASE_NAME":"robackdb","RDS_DATABASE_ENDPOINT_DEMO":"xxxxxxxxxxxx","RDS DATABASE USERNAME_DEMO":"robackdemoadmin","RDS_DATABASE_PASSWORD_DEMO":"xxxxxxxxxxx","S3_BUCKET_NAME_DEMO":"xxxxxxxxx"}'
    secret_name = "RobackSecretPacket"
    secret_value = secrets
    response = create_secret(secret_name, secret_value)
    print(response)

