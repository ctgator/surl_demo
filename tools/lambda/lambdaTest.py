import requests
from requests_auth_aws_sigv4 import AWSSigV4

aws_auth = AWSSigV4('lambda',)
r = requests.request('GET', 'https://3rmo56hpprnkpxra6su5lu3s3m0bsfxh.lambda-url.us-east-1.on.aws/',
    auth=aws_auth)
print(r.text)

form_data={"username":"user0001","password":"pass0001"}
r = requests.request('POST', 'https://3rmo56hpprnkpxra6su5lu3s3m0bsfxh.lambda-url.us-east-1.on.aws/token',
    data=form_data,
    auth=aws_auth)

print(r.text)
