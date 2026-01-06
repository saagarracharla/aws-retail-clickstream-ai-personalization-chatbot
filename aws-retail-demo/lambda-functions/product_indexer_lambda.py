import json
import boto3
import requests
from requests.auth import HTTPBasicAuth

# Product indexing Lambda for OpenSearch
opensearch_client = boto3.client('opensearchserverless', region_name='ca-central-1')
bedrock_runtime = boto3.client('bedrock-runtime', region_name='ca-central-1')

OPENSEARCH_ENDPOINT = "https://search-product-recommendations-xxxxx.ca-central-1.es.amazonaws.com"
EMBEDDING_MODEL = "amazon.titan-embed-text-v2:0"

def get_embedding(text):
    """Generate embedding for product text"""
    response = bedrock_runtime.invoke_model(
        modelId=EMBEDDING_MODEL,
        body=json.dumps({
            "inputText": text,
            "dimensions": 1024
        })
    )
    return json.loads(response['body'].read())['embedding']

def lambda_handler(event, context):
    """Index products from S3 into OpenSearch with embeddings"""
    
    # Sample product data (you'll load this from S3)
    products = [
        {
            "id": 1,
            "title": "Fjallraven - Foldsack No. 1 Backpack, Fits 15 Laptops",
            "price": 109.95,
            "description": "Your perfect pack for everyday use and walks in the forest. Stash your laptop (up to 15 inches) in the padded sleeve",
            "category": "men's clothing",
            "image": "https://fakestoreapi.com/img/81fPKd-2AYL._AC_SL1500_.jpg"
        }
        # Add more products...
    ]
    
    for product in products:
        # Create searchable text
        searchable_text = f"{product['title']} {product['description']} {product['category']}"
        
        # Generate embedding
        embedding = get_embedding(searchable_text)
        
        # Prepare document for OpenSearch
        doc = {
            **product,
            "searchable_text": searchable_text,
            "embedding": embedding
        }
        
        # Index to OpenSearch
        response = requests.post(
            f"{OPENSEARCH_ENDPOINT}/products/_doc/{product['id']}",
            json=doc,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Indexed product {product['id']}: {response.status_code}")
    
    return {
        'statusCode': 200,
        'body': json.dumps('Products indexed successfully')
    }
