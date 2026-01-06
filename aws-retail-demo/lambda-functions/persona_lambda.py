import json
import boto3
import urllib.parse
from decimal import Decimal

s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb', region_name='ca-central-1')
table = dynamodb.Table('UserPersonas')

def convert_floats(obj):
    if isinstance(obj, float):
        return Decimal(str(obj))
    elif isinstance(obj, dict):
        return {k: convert_floats(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_floats(i) for i in obj]
    else:
        return obj

def extract_event(event_type, data):
    """Extracts relevant fields from event based on type"""
    item = data.get("items", [{}])[0]
    if event_type == "product_exposure":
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

def lambda_handler(event, context):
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

                # Check if user exists
                user = table.get_item(Key={'userID': user_id}).get('Item')

                if not user:
                    # New user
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

                # Preserve events
                events = user.get('events', {})
                cart = user.get('cart', [])

                # Log event only if NOT cart related
                if event_type not in ["add_to_cart", "remove_from_cart"]:
                    events.setdefault(event_type, [])
                    events[event_type].append(event_data)

                # Handle cart logic
                if event_type == "add_to_cart":
                    if not any(i["id"] == event_data["id"] for i in cart):
                        cart.append(event_data)
                        print(f"✅ Added to cart for user {user_id}: {event_data}")
                    else:
                        print(f"⚠️ Item already in cart for user {user_id}: {event_data['id']}")
                elif event_type == "remove_from_cart":
                    cart = [i for i in cart if i.get("id") != event_data.get("id")]
                    print(f"🗑️ Removed from cart for user {user_id}: {event_data.get('id')}")

                # Save back
                table.put_item(Item={
                    'userID': user_id,
                    'firstName': first_name,
                    'lastName': last_name,
                    'gender': gender,
                    'age': age,
                    'persona': persona,
                    'events': events,
                    'cart': cart
                })
                print(f"✅ Updated user {user_id} with event {event_type}")

            except Exception as e:
                print(f"❌ Error processing record: {str(e)}")

    return {
        'statusCode': 200,
        'body': json.dumps('Processed user personas & cart (without duplicating cart events)')
    }
