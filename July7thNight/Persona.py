import json
import boto3
import urllib.parse
from decimal import Decimal

s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('UserPersonas')
bedrock = boto3.client('bedrock-runtime')


def convert_floats(obj):
    if isinstance(obj, float):
        return Decimal(str(obj))
    elif isinstance(obj, dict):
        return {k: convert_floats(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_floats(i) for i in obj]
    else:
        return obj


def clean_for_json(obj):
    """Convert Decimals back to floats for JSON serialization."""
    if isinstance(obj, Decimal):
        return float(obj)
    elif isinstance(obj, dict):
        return {k: clean_for_json(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_for_json(i) for i in obj]
    else:
        return obj


def extract_event(event_type, data):
    item = data.get("items", [{}])[0]
    if event_type == "view_item":
        return {
            "id": item.get("id"),
            "name": item.get("name"),
            "category": item.get("category"),
            "price": item.get("price")
        }
    elif event_type in ["add_to_cart", "remove_from_cart"]:
        return {
            "id": item.get("item_id") or item.get("id"),
            "name": item.get("item_name") or item.get("name"),
            "category": item.get("item_category") or item.get("category"),
            "price": item.get("price")
        }
    else:
        return None


def generate_bedrock_persona(user):
    user_clean = clean_for_json(user)

    prompt = f"""
You are a customer persona generator. Based on the following user information, generate a JSON object describing their detailed persona: interests, shopping motivations, preferred product categories, and a persona summary.

User Info:
Name: {user_clean['firstName']} {user_clean['lastName']}
Gender: {user_clean['gender']}
Age: {user_clean['age']}
Existing Persona Tag: {user_clean.get('persona', 'N/A')}
Existing Detailed Persona: {user_clean.get('bedrockPersona', 'N/A')}
Cart: {json.dumps(user_clean['cart'], indent=2)}
Events: {json.dumps(user_clean['events'], indent=2)}

Return JSON like:
{{
  "persona_summary": "...",
  "interests": [...],
  "shopping_motivations": [...],
  "likely_next_purchase": "...",
  "demographics": {{
     "name": "...",
     "gender": "...",
     "age": ...
  }}
}}
"""

    response = bedrock.converse(
        modelId='anthropic.claude-3-sonnet-20240229-v1:0',
        messages=[{
            "role": "user",
            "content": [{"text": prompt}]
        }],
        inferenceConfig={
            "temperature": 0.5,
            "topP": 0.9,
            "maxTokens": 4096
        }
    )

    content = response['output']['message']['content']
    result_text = "".join([c['text'] for c in content])
    return json.loads(result_text)


def lambda_handler(event, context):
    users_to_update = {}

    for record in event['Records']:
        bucket = record['s3']['bucket']['name']
        key = urllib.parse.unquote_plus(record['s3']['object']['key'])
        print("Bucket:", bucket)
        print("Key:", key)

        response = s3.get_object(Bucket=bucket, Key=key)
        content = response['Body'].read().decode('utf-8')

        for line in content.strip().splitlines():
            try:
                data = json.loads(line)
                attributes = data.get("attributes", {})
                user_id = attributes.get("userId")
                first_name = attributes.get("firstName")
                last_name = attributes.get("lastName")
                gender = attributes.get("gender")
                age = attributes.get("age")
                persona = attributes.get("persona")
                event_type = data.get("event_type")

                if not user_id or not event_type:
                    print("Skipped record: Missing userId or event_type")
                    continue

                event_data = extract_event(event_type, data)
                if event_data is None:
                    print(f"Skipped event type {event_type}")
                    continue

                event_data = convert_floats(event_data)

                # Retrieve or init user
                user = users_to_update.get(user_id)
                if not user:
                    user = table.get_item(Key={'userID': user_id}).get('Item')

                if not user:
                    user = {
                        'userID': user_id,
                        'firstName': first_name,
                        'lastName': last_name,
                        'gender': gender,
                        'age': age,
                        'persona': persona,
                        'events': {},
                        'cart': []
                    }

                events = user.get('events', {})
                cart = user.get('cart', [])

                # Log event if not cart
                if event_type not in ["add_to_cart", "remove_from_cart"]:
                    events.setdefault(event_type, [])
                    events[event_type].append(event_data)

                # Handle cart
                if event_type == "add_to_cart":
                    if not any(i["id"] == event_data["id"] for i in cart):
                        cart.append(event_data)
                        print(f"✅ Added to cart: {event_data}")
                elif event_type == "remove_from_cart":
                    cart = [i for i in cart if i["id"] != event_data["id"]]
                    print(f"🗑️ Removed from cart: {event_data['id']}")

                user['events'] = events
                user['cart'] = cart
                users_to_update[user_id] = user

            except Exception as e:
                print(f"❌ Error processing record: {str(e)}")

    # Save users & update Bedrock personas
    for user_id, user in users_to_update.items():
        try:
            updated_persona = generate_bedrock_persona(user)
            user['bedrockPersona'] = convert_floats(updated_persona)
            table.put_item(Item=user)
            print(f"✨ Saved user {user_id} with updated Bedrock persona.")
        except Exception as e:
            print(f"❌ Error generating persona for {user_id}: {str(e)}")

    return {
        'statusCode': 200,
        'body': json.dumps('Processed user personas, cart & updated Bedrock persona')
    }
