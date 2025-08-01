# Clickstream Analytics Infrastructure Deployment

This directory contains CloudFormation templates and scripts to deploy your complete clickstream analytics infrastructure on AWS.

## 🏗️ Architecture Overview

The CloudFormation template creates:

### Core Data Pipeline
- **API Gateway**: REST API for clickstream event ingestion
- **Lambda Function**: Processes and routes clickstream events
- **Kinesis Data Firehose**: Streams data to S3 with buffering and compression
- **S3 Bucket**: Encrypted storage for clickstream data with lifecycle policies
- **DynamoDB Table**: Stores user personas and session data

### Containerized Application
- **ECS Cluster**: Manages containerized applications using Fargate
- **Application Load Balancer**: Distributes traffic across container instances
- **VPC & Networking**: Secure networking with public subnets and security groups
- **CloudWatch Logs**: Centralized logging for all services

### Security & Encryption
- **KMS Key**: Customer-managed encryption key for all services
- **IAM Roles**: Least-privilege access for all components
- **Security Groups**: Network-level security controls

## 📋 Prerequisites

1. **AWS CLI installed and configured**
   ```bash
   aws configure
   ```

2. **Docker image built and ready**
   - Your containerized application should be ready to push to ECR
   - The template assumes image URI: `{AccountId}.dkr.ecr.us-east-1.amazonaws.com/clickstream-app:latest`

3. **Sufficient AWS permissions**
   - CloudFormation, IAM, EC2, ECS, S3, DynamoDB, Lambda, API Gateway, KMS permissions

## 🚀 Quick Start

### Deploy Infrastructure
```bash
# Make scripts executable (if not already)
chmod +x deploy.sh cleanup.sh

# Deploy the complete infrastructure
./deploy.sh
```

### Build and Deploy Your Application
```bash
# 1. Get ECR login token
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin {AccountId}.dkr.ecr.us-east-1.amazonaws.com

# 2. Create ECR repository (if it doesn't exist)
aws ecr create-repository --repository-name clickstream-app --region us-east-1

# 3. Build and tag your Docker image
docker build -t clickstream-app .
docker tag clickstream-app:latest {AccountId}.dkr.ecr.us-east-1.amazonaws.com/clickstream-app:latest

# 4. Push to ECR
docker push {AccountId}.dkr.ecr.us-east-1.amazonaws.com/clickstream-app:latest

# 5. Update ECS service (force new deployment)
aws ecs update-service --cluster clickstream-analytics-dev-cluster --service clickstream-analytics-dev-service --force-new-deployment --region us-east-1
```

### Clean Up Resources
```bash
# Delete all AWS resources
./cleanup.sh
```

## 📁 File Structure

```
DockerV3/
├── clickstream-infrastructure.yaml  # Main CloudFormation template
├── deploy.sh                       # Deployment script
├── cleanup.sh                      # Cleanup script
├── DEPLOYMENT_README.md            # This file
└── README.md                       # Original project README
```

## 🔧 Configuration

### Template Parameters
- **ProjectName**: Prefix for all resource names (default: `clickstream-analytics`)
- **Environment**: Environment name (default: `dev`)
- **ContainerImage**: ECR image URI for your application

### Customization
Edit `clickstream-infrastructure.yaml` to modify:
- Resource sizes (Lambda memory, ECS CPU/memory, etc.)
- Scaling policies
- Security group rules
- S3 lifecycle policies
- DynamoDB billing mode

## 📊 Monitoring & Troubleshooting

### View Stack Status
```bash
aws cloudformation describe-stacks --stack-name clickstream-analytics-stack --region us-east-1
```

### Check ECS Service
```bash
aws ecs describe-services --cluster clickstream-analytics-dev-cluster --services clickstream-analytics-dev-service --region us-east-1
```

### View Application Logs
```bash
aws logs tail /ecs/clickstream-analytics-dev --follow --region us-east-1
```

### Test API Gateway
```bash
# Get API Gateway URL from stack outputs
API_URL=$(aws cloudformation describe-stacks --stack-name clickstream-analytics-stack --region us-east-1 --query 'Stacks[0].Outputs[?OutputKey==`APIGatewayURL`].OutputValue' --output text)

# Test endpoint
curl -X POST $API_URL \
  -H "Content-Type: application/json" \
  -d '{"user_id": "test123", "event": "page_view", "timestamp": "2024-01-01T12:00:00Z"}'
```

## 💰 Cost Optimization

The template includes several cost optimization features:
- **Fargate Spot**: Can be enabled for non-critical workloads
- **S3 Lifecycle Policies**: Automatically transitions data to cheaper storage classes
- **DynamoDB On-Demand**: Pay-per-request pricing
- **Lambda**: Pay-per-invocation with optimized memory settings

### Estimated Monthly Costs (based on previous analysis)
- **Total**: ~$3,335/month for 10K users
- **Bedrock**: ~$2,799 (83% of total) - optimize with provisioned throughput
- **Other services**: ~$536

## 🔒 Security Features

- **Encryption at rest**: All data encrypted with customer-managed KMS keys
- **Encryption in transit**: HTTPS/TLS for all communications
- **IAM least privilege**: Each service has minimal required permissions
- **VPC isolation**: ECS tasks run in private subnets with controlled access
- **Security groups**: Network-level access controls

## 🌍 Multi-Region Deployment

To deploy in multiple regions:
1. Update the `REGION` variable in `deploy.sh`
2. Ensure your container images are replicated to the target region's ECR
3. Run the deployment script in each desired region

## 🆘 Support

If you encounter issues:
1. Check CloudFormation events in the AWS Console
2. Review CloudWatch logs for your services
3. Verify IAM permissions
4. Ensure your Docker image is properly built and pushed to ECR

## 📝 Notes

- The template creates resources that may incur AWS charges
- Always run `./cleanup.sh` when done to avoid unnecessary costs
- Keep your AWS credentials secure and use IAM roles when possible
- Monitor your AWS billing dashboard regularly

---

**Happy deploying! 🚀**
