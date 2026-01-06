#!/bin/bash

# Set up ECR repository and Fargate cluster
# Region: ca-central-1

echo "🐳 Setting up ECR and Fargate in ca-central-1..."

# Create ECR repository
echo "📦 Creating ECR repository..."
aws ecr create-repository \
    --repository-name retail-web-app \
    --region ca-central-1

# Create ECS cluster
echo "🚀 Creating ECS Fargate cluster..."
aws ecs create-cluster \
    --cluster-name retail-cluster \
    --capacity-providers FARGATE \
    --default-capacity-provider-strategy capacityProvider=FARGATE,weight=1 \
    --region ca-central-1

# Create VPC for Fargate (if needed)
echo "🌐 Creating VPC for Fargate..."
aws ec2 create-vpc \
    --cidr-block 10.0.0.0/16 \
    --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=retail-vpc}]' \
    --region ca-central-1

echo "✅ ECR and Fargate setup complete!"
echo "📝 Next: Build and push Docker image to ECR"
