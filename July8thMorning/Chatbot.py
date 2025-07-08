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

        # fetch user persona
        persona_resp = user_table.get_item(Key={"userID": user_id})
        persona_item = persona_resp.get("Item")
        if not persona_item:
            return {
                "statusCode": 404,
                "body": json.dumps({"error": "User persona not found"})
            }

        persona_context = json.dumps(persona_item, indent=2, default=decimal_default)

        # fetch last 5 chat history
        history_resp = history_table.query(
            KeyConditionExpression=boto3.dynamodb.conditions.Key("userID").eq(user_id),
            ScanIndexForward=False,
            Limit=5
        )
        history_items = history_resp.get("Items", [])

        chat_history_text = "\n".join(
            f"User: {item['question']}\nBot: {item['answer']}"
            for item in reversed(history_items)
        )

        # build strict prompt
        query_with_context = (
            "You are a helpful shopping assistant for an online store. "
            "Only recommend or answer questions based on the provided knowledge base and user persona below. "
            "Do NOT fabricate information or recommend items that are not in the knowledge base. "
            "If you don't find relevant information in the knowledge base, respond with 'I couldn’t find relevant products for your request.'\n\n"
            f"User Persona:\n{persona_context}\n\n"
            f"Recent Conversation:\n{chat_history_text}\n\n"
            f"Current Question:\n{question}\n\n"
            "Your response:"
        )

        # call Bedrock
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

        # save to chat history
        chat_id = str(uuid.uuid4())
        timestamp = int(time.time())

        history_table.put_item(Item={
            "userID": user_id,
            "chatID": chat_id,
            "timestamp": timestamp,
            "question": question,
            "answer": answer
        })

        return {
            "statusCode": 200,
            "body": json.dumps({"answer": answer}, default=decimal_default)
        }

    except Exception as e:
        print(f"Error: {e}")
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }
