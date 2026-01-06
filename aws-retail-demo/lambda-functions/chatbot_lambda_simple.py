import boto3
import json
import uuid
import time
import decimal

bedrock_runtime = boto3.client("bedrock-runtime", region_name="ca-central-1")
dynamodb = boto3.resource("dynamodb", region_name="ca-central-1")

user_table = dynamodb.Table("UserPersonas")
history_table = dynamodb.Table("ChatHistory")

MODEL_ID = "meta.llama3-8b-instruct-v1:0"

# helper to handle Decimal serialization
def decimal_default(obj):
    if isinstance(obj, decimal.Decimal):
        return float(obj)
    raise TypeError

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

        # 👨💻 build prompt
        persona_context = json.dumps(persona_item, indent=2, default=decimal_default)
        history_context = "\n".join(
            f"Q: {msg['question']}\nA: {msg['answer'] or ''}" for msg in history[:-1]
        )
        
        prompt = f"""You are a helpful shopping assistant for a retail store. Based on the user's persona and shopping history, provide personalized recommendations and answers.

User Persona:
{persona_context}

Chat History:
{history_context}

New Question: {question}

Please provide a helpful, personalized response based on the user's information above. Be conversational and focus on their shopping preferences and behavior patterns."""

        # 📄 call Bedrock with Llama 3
        response = bedrock_runtime.invoke_model(
            modelId=MODEL_ID,
            body=json.dumps({
                "prompt": f"<|begin_of_text|><|start_header_id|>user<|end_header_id|>\n{prompt}<|eot_id|><|start_header_id|>assistant<|end_header_id|>",
                "max_gen_len": 1000,
                "temperature": 0.7,
                "top_p": 0.9
            })
        )

        response_body = json.loads(response['body'].read())
        answer = response_body['generation']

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
        print(f"Error: {str(e)}")
        return {
            "statusCode": 500,
            "headers": {
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'POST, OPTIONS'
            },
            "body": json.dumps({"error": str(e)})
        }
