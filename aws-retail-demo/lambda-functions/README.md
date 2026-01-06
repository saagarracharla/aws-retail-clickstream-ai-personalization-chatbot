# AWS Lambda Functions

Serverless backend services for the retail analytics platform.

## Functions

### `clickstream_lambda_s3.py`
- **Purpose**: Real-time clickstream data ingestion
- **Trigger**: API Gateway POST requests
- **Output**: Structured data stored in S3 data lake
- **Features**: Event validation, data transformation, error handling

### `persona_lambda.py`
- **Purpose**: ML-driven customer persona generation
- **Trigger**: S3 object creation events
- **Output**: User personas stored in DynamoDB
- **Features**: Behavioral analysis, segmentation algorithms

### `chatbot_lambda.py`
- **Purpose**: AI-powered customer interactions
- **Trigger**: API Gateway POST requests
- **Integration**: Amazon Bedrock (Llama 3 model)
- **Features**: Context-aware responses, personalization

## Architecture

Each Lambda function follows serverless best practices:
- Environment variable configuration
- Proper error handling and logging
- IAM least-privilege access
- Optimized cold start performance
