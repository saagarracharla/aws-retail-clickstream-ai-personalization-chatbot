# Production Deployment Scripts

Automated AWS infrastructure deployment for the retail analytics system.

## Scripts

- `setup-dynamodb.sh` - Creates DynamoDB tables for user personas and chat history
- `setup-api-gateway.sh` - Configures REST API endpoints with CORS
- `deploy-lambdas.sh` - Deploys serverless functions to AWS Lambda
- `deploy-frontend.sh` - Builds and deploys containerized frontend to ECS

## Usage

```bash
# Deploy complete infrastructure
./setup-dynamodb.sh
./setup-api-gateway.sh
./deploy-lambdas.sh
./deploy-frontend.sh
```

## Requirements

- AWS CLI configured with appropriate permissions
- Docker installed for container builds
- IAM roles for Lambda execution and ECS tasks
