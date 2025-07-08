import boto3
import json
import uuid
import time
import decimal

bedrock_agent = boto3.client("bedrock-agent-runtime")
dynamodb = boto3.resource("dynamodb")

user_table = dynamodb.Table("UserPersonas")
history_table = dynamodb.Table("ChatHistory")

KB_ID = "KSRHPSGLLD"
MODEL_ARN = "arn:aws:bedrock:us-east-1::foundation-model/anthropic.claude-3-sonnet-20240229-v1:0"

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
                "body": json.dumps({"error": "Missing question or userID"})
            }

        # 📄 fetch user persona
        persona_resp = user_table.get_item(Key={"userID": user_id})
        persona_item = persona_resp.get("Item")
        if not persona_item:
            return {
                "statusCode": 404,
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

        # 👨‍💻 build prompt
        persona_context = json.dumps(persona_item, indent=2, default=decimal_default)
        history_context = "\n".join(
            f"Q: {msg['question']}\nA: {msg['answer'] or ''}" for msg in history[:-1]
        )
        query_with_context = (
            f"User Persona:\n{persona_context}\n\n"
            f"Chat History:\n{history_context}\n\n"
            f"New Question:\n{question}"
        )

        # 📄 call Bedrock
        response = bedrock_agent.retrieve_and_generate(
            input={"text": query_with_context},
            retrieveAndGenerateConfiguration={
                "type": "KNOWLEDGE_BASE",
                "knowledgeBaseConfiguration": {
                    "knowledgeBaseId": KB_ID,
                    "modelArn": MODEL_ARN
                }
            }
        )

        answer = response["output"]["text"]

        # 📄 update last message with answer
        history[-1]["answer"] = answer

        # 📝 save updated history back
        history_table.put_item(Item={
            "userID": user_id,
            "history": history
        })

        return {
            "statusCode": 200,
            "body": json.dumps({"answer": answer}, default=decimal_default)
        }

    except Exception as e:
        print(e)
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }
