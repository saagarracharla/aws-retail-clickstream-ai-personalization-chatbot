import boto3
import json
import uuid
import time
import decimal
import requests

bedrock_runtime = boto3.client("bedrock-runtime", region_name="ca-central-1")
dynamodb = boto3.resource("dynamodb", region_name="ca-central-1")

user_table = dynamodb.Table("UserPersonas")
history_table = dynamodb.Table("ChatHistory")

MODEL_ID = "anthropic.claude-3-sonnet-20240229-v1:0"
EMBEDDING_MODEL = "amazon.titan-embed-text-v2:0"
OPENSEARCH_ENDPOINT = "https://search-product-recommendations-xxxxx.ca-central-1.es.amazonaws.com"

# helper to handle Decimal serialization
def decimal_default(obj):
    if isinstance(obj, decimal.Decimal):
        return float(obj)
    raise TypeError

def get_embedding(text):
    """Generate embedding for search query"""
    response = bedrock_runtime.invoke_model(
        modelId=EMBEDDING_MODEL,
        body=json.dumps({
            "inputText": text,
            "dimensions": 1024
        })
    )
    return json.loads(response['body'].read())['embedding']

def search_products(query, user_persona):
    """Search products using OpenSearch vector similarity"""
    try:
        # Generate embedding for search query
        query_embedding = get_embedding(query)
        
        # Search OpenSearch with vector similarity
        search_body = {
            "query": {
                "script_score": {
                    "query": {"match_all": {}},
                    "script": {
                        "source": "cosineSimilarity(params.query_vector, 'embedding') + 1.0",
                        "params": {"query_vector": query_embedding}
                    }
                }
            },
            "size": 5
        }
        
        response = requests.post(
            f"{OPENSEARCH_ENDPOINT}/products/_search",
            json=search_body,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            results = response.json()
            products = []
            for hit in results['hits']['hits']:
                product = hit['_source']
                products.append({
                    "title": product['title'],
                    "price": product['price'],
                    "category": product['category'],
                    "description": product['description'][:100] + "..."
                })
            return products
        else:
            return []
    except Exception as e:
        print(f"Product search error: {e}")
        return []

def lambda_handler(event, context):
    try:
        body = json.loads(event.get("body", "{}"))
        question = body.get("question")
        user_id = body.get("userID")

        if not question or not user_id:
            return {
                "statusCode": 400,
                "headers": {
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Headers': 'Content-Type',
                    'Access-Control-Allow-Methods': 'POST, OPTIONS'
                },
                "body": json.dumps({"error": "Missing question or userID"})
            }

        # 📄 fetch user persona
        persona_resp = user_table.get_item(Key={"userID": user_id})
        persona_item = persona_resp.get("Item")
        if not persona_item:
            return {
                "statusCode": 404,
                "headers": {
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Headers': 'Content-Type',
                    'Access-Control-Allow-Methods': 'POST, OPTIONS'
                },
                "body": json.dumps({"error": "User persona not found"})
            }

        # 📄 fetch existing chat history
        history_resp = history_table.get_item(Key={"userID": user_id})
        history_item = history_resp.get("Item")
        history = history_item.get("history", []) if history_item else []

        # 📄 append new user message
        timestamp = int(time.time())
        chat_id = str(uuid.uuid4())
        history.append({
            "chatID": chat_id,
            "timestamp": timestamp,
            "question": question,
            "answer": None  # we'll fill this after Bedrock responds
        })

        # 👨💻 build prompt with product search
        persona_context = json.dumps(persona_item, indent=2, default=decimal_default)
        history_context = "\n".join(
            f"Q: {msg['question']}\nA: {msg['answer'] or ''}" for msg in history[:-1]
        )
        
        # Search for relevant products
        relevant_products = search_products(question, persona_item)
        products_context = ""
        if relevant_products:
            products_context = f"\n\nRelevant Products:\n{json.dumps(relevant_products, indent=2)}"
        
        prompt = f"""You are a helpful shopping assistant for a retail store. Based on the user's persona, shopping history, and available products, provide personalized recommendations and answers.

User Persona:
{persona_context}

Chat History:
{history_context}
{products_context}

New Question: {question}

Please provide a helpful, personalized response. If the user is asking about products, use the relevant products above to make specific recommendations based on their persona and preferences."""

        # 📄 call Bedrock
        response = bedrock_runtime.invoke_model(
            modelId=MODEL_ID,
            body=json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 1000,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            })
        )

        response_body = json.loads(response['body'].read())
        answer = response_body['content'][0]['text']

        # 📄 update last message with answer
        history[-1]["answer"] = answer

        # 📝 save updated history back
        history_table.put_item(Item={
            "userID": user_id,
            "history": history
        })

        return {
            "statusCode": 200,
            "headers": {
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'POST, OPTIONS'
            },
            "body": json.dumps({"answer": answer}, default=decimal_default)
        }

    except Exception as e:
        print(e)
        return {
            "statusCode": 500,
            "headers": {
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'POST, OPTIONS'
            },
            "body": json.dumps({"error": str(e)})
        }
