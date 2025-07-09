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

# 📄 helper to handle Decimal serialization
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
            "answer": None  # fill after RAG
        })

        # 👨‍💻 build context
        if persona_item:
            persona_summary = persona_item.get("bedrockPersona", {})
            cart = persona_item.get("cart", [])
            viewed = persona_item.get("events", {}).get("view_item", [])
        else:
            persona_summary = "No persona yet — treat the user as a new customer."
            cart, viewed = [], []

        history_context = "\n".join(
            f"Q: {msg['question']}\nA: {msg['answer'] or ''}" for msg in history[:-1]
        )

        # 🚀 build full prompt
        query_with_context = (
            "You are a helpful, conversational shopping assistant. "
            "You respond to the customer’s questions in a friendly, conversational tone, "
            "leveraging the provided persona, cart, and viewed items to make recommendations. "
            "If the customer’s cart contains relevant items, recommend those first. "
            "If not, fallback to recently viewed items. If neither is helpful, use the persona to recommend something appropriate.\n\n"
            "User Persona (use this to understand the customer):\n"
            f"User Persona (use this to understand the customer):\n"
            f"{json.dumps(persona_summary, indent=2, default=decimal_default)}\n\n"
            f"Current Cart (prioritize these when recommending):\n"
            f"{json.dumps(cart, indent=2, default=decimal_default)}\n\n"
            f"Recently Viewed Items (use these only if cart is empty):\n"
            f"{json.dumps(viewed, indent=2, default=decimal_default)}\n\n"
            f"Previous Chat History:\n"
            f"{history_context}\n\n"
            f"New Question:\n{question}\n\n"
            "IMPORTANT: Always recommend products already in the cart first, using their exact names & IDs, then fallback to recently viewed if cart is empty. "
            "Leverage the full persona information above to make recommendations that align with their motivations, interests, and likely next purchase."
        )



        # 📄 call Bedrock RAG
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

        # 📄 save answer to history
        history[-1]["answer"] = answer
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
