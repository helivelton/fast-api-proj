#!/bin/bash
set -e

# Configuration
TERRAFORM_DIR="../terraform-projects"

# Get ECR repo from terraform
cd $TERRAFORM_DIR
ECR_REPO=$(terraform output -raw ecr_repository_url)
cd - > /dev/null

echo "==> Building and pushing Docker image for linux/amd64..."
docker buildx build --platform linux/amd64 --no-cache -t $ECR_REPO:latest --push .

echo "==> Redeploying EC2 instance..."
cd $TERRAFORM_DIR
terraform taint 'module.ec2_api[0].aws_instance.api'
terraform apply -auto-approve

echo ""
echo "==> Deployment complete!"
terraform output api_url
