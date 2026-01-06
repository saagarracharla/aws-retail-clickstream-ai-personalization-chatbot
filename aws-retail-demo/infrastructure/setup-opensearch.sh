#!/bin/bash

# Set up OpenSearch cluster for product recommendations
# Region: ca-central-1

echo "🔍 Setting up OpenSearch cluster in ca-central-1..."

# Create OpenSearch domain
aws opensearch create-domain \
    --domain-name "product-recommendations" \
    --engine-version "OpenSearch_2.3" \
    --cluster-config InstanceType=t3.small.search,InstanceCount=1 \
    --ebs-options EBSEnabled=true,VolumeType=gp3,VolumeSize=20 \
    --access-policies '{
        "Version": "2012-10-17",
        "Statement": [
            {
                "Effect": "Allow",
                "Principal": {
                    "AWS": "*"
                },
                "Action": "es:*",
                "Resource": "arn:aws:es:ca-central-1:YOUR_ACCOUNT_ID:domain/product-recommendations/*"
            }
        ]
    }' \
    --region ca-central-1

echo "⏳ OpenSearch cluster is being created (this takes ~15 minutes)..."
echo "📝 You can check status with: aws opensearch describe-domain --domain-name product-recommendations --region ca-central-1"
