#!/bin/bash

# Clickstream Analytics Infrastructure Deployment Script
# This script deploys the complete infrastructure using CloudFormation

set -e

# Configuration
STACK_NAME="clickstream-analytics-stack"
TEMPLATE_FILE="clickstream-infrastructure.yaml"
REGION="us-east-1"
PROJECT_NAME="clickstream-analytics"
ENVIRONMENT="dev"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}🚀 Clickstream Analytics Infrastructure Deployment${NC}"
echo "=================================================="

# Check if AWS CLI is installed
if ! command -v aws &> /dev/null; then
    echo -e "${RED}❌ AWS CLI is not installed. Please install it first.${NC}"
    exit 1
fi

# Check if user is logged in to AWS
if ! aws sts get-caller-identity &> /dev/null; then
    echo -e "${RED}❌ AWS credentials not configured. Please run 'aws configure' first.${NC}"
    exit 1
fi

# Get AWS Account ID
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
echo -e "${YELLOW}📋 AWS Account ID: ${ACCOUNT_ID}${NC}"

# Check if template file exists
if [ ! -f "$TEMPLATE_FILE" ]; then
    echo -e "${RED}❌ Template file $TEMPLATE_FILE not found!${NC}"
    exit 1
fi

# Validate CloudFormation template
echo -e "${YELLOW}🔍 Validating CloudFormation template...${NC}"
aws cloudformation validate-template --template-body file://$TEMPLATE_FILE --region $REGION

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Template validation successful!${NC}"
else
    echo -e "${RED}❌ Template validation failed!${NC}"
    exit 1
fi

# Check if stack already exists
STACK_EXISTS=$(aws cloudformation describe-stacks --stack-name $STACK_NAME --region $REGION 2>/dev/null || echo "false")

if [ "$STACK_EXISTS" != "false" ]; then
    echo -e "${YELLOW}⚠️  Stack $STACK_NAME already exists. Updating...${NC}"
    OPERATION="update-stack"
    OPERATION_NAME="Update"
else
    echo -e "${YELLOW}🆕 Creating new stack $STACK_NAME...${NC}"
    OPERATION="create-stack"
    OPERATION_NAME="Create"
fi

# Deploy the stack
echo -e "${YELLOW}🚀 ${OPERATION_NAME}ing CloudFormation stack...${NC}"

aws cloudformation $OPERATION \
    --stack-name $STACK_NAME \
    --template-body file://$TEMPLATE_FILE \
    --parameters \
        ParameterKey=ProjectName,ParameterValue=$PROJECT_NAME \
        ParameterKey=Environment,ParameterValue=$ENVIRONMENT \
        ParameterKey=ContainerImage,ParameterValue=$ACCOUNT_ID.dkr.ecr.$REGION.amazonaws.com/clickstream-app:latest \
    --capabilities CAPABILITY_IAM \
    --region $REGION

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Stack $OPERATION_NAME initiated successfully!${NC}"
else
    echo -e "${RED}❌ Stack $OPERATION_NAME failed!${NC}"
    exit 1
fi

# Wait for stack operation to complete
echo -e "${YELLOW}⏳ Waiting for stack operation to complete...${NC}"
echo "This may take several minutes..."

if [ "$OPERATION" = "create-stack" ]; then
    aws cloudformation wait stack-create-complete --stack-name $STACK_NAME --region $REGION
    WAIT_RESULT=$?
else
    aws cloudformation wait stack-update-complete --stack-name $STACK_NAME --region $REGION
    WAIT_RESULT=$?
fi

if [ $WAIT_RESULT -eq 0 ]; then
    echo -e "${GREEN}🎉 Stack operation completed successfully!${NC}"
else
    echo -e "${RED}❌ Stack operation failed or timed out!${NC}"
    echo "Check the CloudFormation console for more details."
    exit 1
fi

# Get stack outputs
echo -e "${YELLOW}📋 Stack Outputs:${NC}"
echo "=================="

aws cloudformation describe-stacks \
    --stack-name $STACK_NAME \
    --region $REGION \
    --query 'Stacks[0].Outputs[*].[OutputKey,OutputValue]' \
    --output table

echo ""
echo -e "${GREEN}🎊 Deployment completed successfully!${NC}"
echo ""
echo -e "${YELLOW}Next Steps:${NC}"
echo "1. Build and push your Docker image to ECR"
echo "2. Update the ECS service to use the new image"
echo "3. Test your API Gateway endpoint"
echo "4. Configure your mobile/web SDKs to use the API Gateway URL"
echo ""
echo -e "${YELLOW}Useful Commands:${NC}"
echo "• View stack in console: https://console.aws.amazon.com/cloudformation/home?region=$REGION#/stacks/stackinfo?stackId=$STACK_NAME"
echo "• Delete stack: aws cloudformation delete-stack --stack-name $STACK_NAME --region $REGION"
echo "• View logs: aws logs tail /ecs/$PROJECT_NAME-$ENVIRONMENT --follow"
