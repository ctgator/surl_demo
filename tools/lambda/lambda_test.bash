aws ecr get-login-password --region us-east-1 
curl -XGET "https://3rmo56hpprnkpxra6su5lu3s3m0bsfxh.lambda-url.us-east-1.on.aws/" \
  -d '{"resource": "/", "path": "/", "httpMethod": "GET", "requestContext": {}, "multiValueQueryStringParameters": null}'
#  -d '{"httpMethod": "GET", "requestContext": {}, "multiValueQueryStringParameters": null}'

