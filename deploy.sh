#!/bin/bash
set -e

# Configuration
AWS_PROFILE="personal"
AWS_REGION="us-east-1"
ECR_REPO="576924455129.dkr.ecr.us-east-1.amazonaws.com/portfolio-dev-api"
IMAGE_TAG="latest"

export AWS_PROFILE

echo "==> Building Docker image..."
docker build -t portfolio-api .

echo "==> Logging into ECR (using profile: $AWS_PROFILE)..."
aws ecr get-login-password --region $AWS_REGION --profile $AWS_PROFILE | docker login --username AWS --password-stdin $ECR_REPO

echo "==> Tagging image..."
docker tag portfolio-api:latest $ECR_REPO:$IMAGE_TAG

echo "==> Pushing to ECR..."
docker push $ECR_REPO:$IMAGE_TAG

echo "==> Done! Image pushed to $ECR_REPO:$IMAGE_TAG"
echo ""
echo "To update the EC2 instance, run:"
echo "  cd /Users/helivelton/projects/terraform-projects"
echo "  terraform apply"
echo ""
echo "Or SSH into EC2 via SSM and restart the container:"
echo "  aws ssm start-session --target i-0aed03fdbe1dfd3a5 --region us-east-1"
echo "  sudo docker pull $ECR_REPO:$IMAGE_TAG"
echo "  sudo docker stop api && sudo docker rm api"
echo "  sudo docker run -d --name api --restart always -p 8000:8000 \\"
echo "    -e DATABASE_URL=\$DATABASE_URL -e SECRET_KEY=\$SECRET_KEY \\"
echo "    $ECR_REPO:$IMAGE_TAG"
