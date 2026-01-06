#!/bin/bash

# Deploy AWS Lambda functions for retail analytics system

echo "Deploying Lambda functions..."

# Deploy clickstream ingestion function
echo "Deploying clickstream-ingestion function..."
aws lambda create-function \
    --function-name clickstream-ingestion \
    --runtime python3.9 \
    --role arn:aws:iam::YOUR_ACCOUNT_ID:role/lambda-execution-role \
    --handler clickstream_lambda_s3.lambda_handler \
    --zip-file fileb://clickstream_lambda_s3.zip \
    --region ca-central-1

# Deploy persona generation function  
echo "Deploying persona-generation function..."
aws lambda create-function \
    --function-name persona-generation \
    --runtime python3.9 \
    --role arn:aws:iam::YOUR_ACCOUNT_ID:role/lambda-execution-role \
    --handler persona_lambda.lambda_handler \
    --zip-file fileb://persona_lambda.zip \
    --region ca-central-1

# Deploy AI chatbot function
echo "Deploying ai-chatbot function..."
aws lambda create-function \
    --function-name ai-chatbot \
    --runtime python3.9 \
    --role arn:aws:iam::YOUR_ACCOUNT_ID:role/lambda-execution-role \
    --handler chatbot_lambda.lambda_handler \
    --zip-file fileb://chatbot_lambda.zip \
    --region ca-central-1

echo "Lambda functions deployed successfully!"
