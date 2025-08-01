#!/bin/bash

# Clickstream Analytics Infrastructure Cleanup Script
# This script safely tears down all resources created by the CloudFormation template

set -e

# Configuration
STACK_NAME="clickstream-analytics-stack"
REGION="us-east-1"
PROJECT_NAME="clickstream-analytics"
ENVIRONMENT="dev"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${RED}🧹 Clickstream Analytics Infrastructure Cleanup${NC}"
echo "================================================="

# Warning message
echo -e "${YELLOW}⚠️  WARNING: This will delete ALL resources created by the CloudFormation stack!${NC}"
echo -e "${YELLOW}This includes:${NC}"
echo "• S3 bucket and all data"
echo "• DynamoDB table and all data"
echo "• ECS cluster and services"
echo "• Lambda functions"
echo "• API Gateway"
echo "• KMS keys"
echo "• VPC and networking components"
echo ""

read -p "Are you sure you want to proceed? (type 'yes' to confirm): " CONFIRM

if [ "$CONFIRM" != "yes" ]; then
    echo -e "${GREEN}✅ Cleanup cancelled.${NC}"
    exit 0
fi

# Check if AWS CLI is installed
if ! command -v aws &> /dev/null; then
    echo -e "${RED}❌ AWS CLI is not installed.${NC}"
    exit 1
fi

# Check if user is logged in to AWS
if ! aws sts get-caller-identity &> /dev/null; then
    echo -e "${RED}❌ AWS credentials not configured.${NC}"
    exit 1
fi

# Check if stack exists
STACK_EXISTS=$(aws cloudformation describe-stacks --stack-name $STACK_NAME --region $REGION 2>/dev/null || echo "false")

if [ "$STACK_EXISTS" = "false" ]; then
    echo -e "${YELLOW}⚠️  Stack $STACK_NAME does not exist or has already been deleted.${NC}"
    exit 0
fi

# Get S3 bucket name from stack outputs
echo -e "${YELLOW}🔍 Getting S3 bucket name from stack...${NC}"
S3_BUCKET=$(aws cloudformation describe-stacks \
    --stack-name $STACK_NAME \
    --region $REGION \
    --query 'Stacks[0].Outputs[?OutputKey==`S3BucketName`].OutputValue' \
    --output text 2>/dev/null || echo "")

# Empty S3 bucket if it exists
if [ ! -z "$S3_BUCKET" ] && [ "$S3_BUCKET" != "None" ]; then
    echo -e "${YELLOW}🗑️  Emptying S3 bucket: $S3_BUCKET${NC}"
    
    # Check if bucket exists
    if aws s3 ls "s3://$S3_BUCKET" &> /dev/null; then
        # Delete all objects and versions
        aws s3 rm "s3://$S3_BUCKET" --recursive
        
        # Delete any incomplete multipart uploads
        aws s3api list-multipart-uploads --bucket "$S3_BUCKET" --query 'Uploads[].{Key:Key,UploadId:UploadId}' --output text | \
        while read key upload_id; do
            if [ ! -z "$key" ] && [ ! -z "$upload_id" ]; then
                aws s3api abort-multipart-upload --bucket "$S3_BUCKET" --key "$key" --upload-id "$upload_id"
            fi
        done
        
        echo -e "${GREEN}✅ S3 bucket emptied successfully.${NC}"
    else
        echo -e "${YELLOW}⚠️  S3 bucket $S3_BUCKET not found or already deleted.${NC}"
    fi
fi

# Scale down ECS service to 0 to speed up deletion
echo -e "${YELLOW}⬇️  Scaling down ECS service...${NC}"
ECS_CLUSTER=$(aws cloudformation describe-stacks \
    --stack-name $STACK_NAME \
    --region $REGION \
    --query 'Stacks[0].Outputs[?OutputKey==`ECSClusterName`].OutputValue' \
    --output text 2>/dev/null || echo "")

if [ ! -z "$ECS_CLUSTER" ] && [ "$ECS_CLUSTER" != "None" ]; then
    SERVICE_NAME="$PROJECT_NAME-$ENVIRONMENT-service"
    aws ecs update-service \
        --cluster "$ECS_CLUSTER" \
        --service "$SERVICE_NAME" \
        --desired-count 0 \
        --region $REGION &> /dev/null || echo "Service not found or already scaled down"
fi

# Delete the CloudFormation stack
echo -e "${YELLOW}🗑️  Deleting CloudFormation stack: $STACK_NAME${NC}"
aws cloudformation delete-stack --stack-name $STACK_NAME --region $REGION

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Stack deletion initiated successfully!${NC}"
else
    echo -e "${RED}❌ Stack deletion failed!${NC}"
    exit 1
fi

# Wait for stack deletion to complete
echo -e "${YELLOW}⏳ Waiting for stack deletion to complete...${NC}"
echo "This may take several minutes..."

aws cloudformation wait stack-delete-complete --stack-name $STACK_NAME --region $REGION

if [ $? -eq 0 ]; then
    echo -e "${GREEN}🎉 Stack deleted successfully!${NC}"
else
    echo -e "${RED}❌ Stack deletion failed or timed out!${NC}"
    echo "Check the CloudFormation console for more details."
    echo "You may need to manually delete some resources."
    exit 1
fi

echo ""
echo -e "${GREEN}🎊 Cleanup completed successfully!${NC}"
echo ""
echo -e "${YELLOW}Note:${NC}"
echo "• All AWS resources have been deleted"
echo "• Your local files and Docker images are preserved"
echo "• You can redeploy anytime using ./deploy.sh"
