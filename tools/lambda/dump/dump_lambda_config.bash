#!/bin/bash

services=(
    "lambda list-functions"
    "ec2 describe-instances"
    "s3api list-buckets"
    "rds describe-db-instances"
    "iam list-roles"
    "iam list-policies"
    "ec2 describe-security-groups"
)

for service in "${services[@]}"; do
    service_name=$(echo $service | awk '{print $1}')
    command="aws $service --output json"
    echo "Running: $command"
    $command > "${service_name}.json"
done
