#!/bin/bash

# Deploy Lambda Functions for Clickstream Analytics
# Region: ca-central-1

echo "🚀 Deploying Lambda functions to ca-central-1..."

# Create deployment packages
echo "📦 Creating deployment packages..."

# Clickstream Lambda
cd clickstream_lambda
zip -r ../clickstream_lambda.zip .
cd ..

# Persona Lambda  
cd persona_lambda
zip -r ../persona_lambda.zip .
cd ..

# Chatbot Lambda
cd chatbot_lambda
zip -r ../chatbot_lambda.zip .
cd ..

# Deploy Clickstream Lambda
echo "🔄 Deploying Clickstream Lambda..."
aws lambda create-function \
    --function-name clickstream-ingestion \
    --runtime python3.9 \
    --role arn:aws:iam::125667709386:role/lambda-execution-role \
    --handler clickstream_lambda.lambda_handler \
    --zip-file fileb://clickstream_lambda.zip \
    --region ca-central-1

# Deploy Persona Lambda
echo "🔄 Deploying Persona Lambda..."
aws lambda create-function \
    --function-name persona-generation \
    --runtime python3.9 \
    --role arn:aws:iam::125667709386:role/lambda-execution-role \
    --handler persona_lambda.lambda_handler \
    --zip-file fileb://persona_lambda.zip \
    --region ca-central-1

# Deploy Chatbot Lambda
echo "🔄 Deploying Chatbot Lambda..."
aws lambda create-function \
    --function-name ai-chatbot \
    --runtime python3.9 \
    --role arn:aws:iam::125667709386:role/lambda-execution-role \
    --handler chatbot_lambda.lambda_handler \
    --zip-file fileb://chatbot_lambda.zip \
    --region ca-central-1

echo "✅ Lambda deployment complete!"
echo "📝 Note: You may need to create the IAM role 'lambda-execution-role' first"
