#!/bin/bash
set -e

REGION="eu-west-2"
ECR_URL=$(terraform -chdir=terraform output -raw ecr_repository_url)
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

echo "Logging into ECR..."
aws ecr get-login-password --region "$REGION" \
  | docker login --username AWS --password-stdin "$ACCOUNT_ID.dkr.ecr.$REGION.amazonaws.com"

echo "Building image..."
docker build --platform linux/amd64 -t fineweb-processing .

echo "Tagging and pushing..."
docker tag fineweb-processing:latest "$ECR_URL:latest"
docker push "$ECR_URL:latest"

echo "Done: $ECR_URL:latest"
