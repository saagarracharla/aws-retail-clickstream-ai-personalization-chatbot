import json
import boto3
import urllib.parse

s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('UserPersonas')

def lambda_handler(event, context):
    for record in event['Records']:
        bucket = record['s3']['bucket']['name']
        key = urllib.parse.unquote_plus(record['s3']['object']['key'])
        print("Bucket:", bucket)
        print("Key:", key)

        response = s3.get_object(Bucket=bucket, Key=key)
        content = response['Body'].read().decode('utf-8')

        # The file may contain multiple JSON objects separated by newlines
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

                if user_id:
                    table.put_item(Item={
                        'userID': user_id,
                        'firstName': first_name,
                        'lastName': last_name,
                        'gender': gender,
                        'age': age,
                        'persona': persona
                    })
                    print(f"Stored/Updated user {user_id}")
                else:
                    print("Skipped record: No userId")

            except Exception as e:
                print(f"Error processing record: {str(e)}")

    return {
        'statusCode': 200,
        'body': json.dumps('Processed user personas')
    }





import json
import boto3
import urllib.parse

s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('UserPersonas')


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
    elif event_type == "add_to_cart":
        return {
            "item_id": item.get("item_id"),
            "item_name": item.get("item_name"),
            "item_category": item.get("item_category"),
            "price": item.get("price")
        }
    elif event_type == "view_item":
        return {
            "id": item.get("id"),
            "name": item.get("name"),
            "category": item.get("category"),
            "price": item.get("price")
        }
    elif event_type == "remove_from_cart":
        return {
            "id": item.get("id"),
            "name": item.get("name"),
            "price": item.get("price")
        }
    elif event_type == "view_cart":
        return {"value": data.get("attributes", {}).get("value")}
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

                # Check if user exists
                user = table.get_item(Key={'userID': user_id}).get('Item')

                if user:
                    # Update: Append event to existing list
                    table.update_item(
                        Key={'userID': user_id},
                        UpdateExpression=f"""
                            SET 
                                firstName = :firstName,
                                lastName = :lastName,
                                gender = :gender,
                                age = :age,
                                persona = :persona,
                                events.#etype = list_append(if_not_exists(events.#etype, :empty_list), :event_data)
                        """,
                        ExpressionAttributeNames={'#etype': event_type},
                        ExpressionAttributeValues={
                            ':firstName': first_name,
                            ':lastName': last_name,
                            ':gender': gender,
                            ':age': age,
                            ':persona': persona,
                            ':event_data': [event_data],
                            ':empty_list': []
                        }
                    )
                    print(f"Updated user {user_id} with event {event_type}")
                else:
                    # Create: New user item
                    table.put_item(Item={
                        'userID': user_id,
                        'firstName': first_name,
                        'lastName': last_name,
                        'gender': gender,
                        'age': age,
                        'persona': persona,
                        'events': {
                            event_type: [event_data]
                        }
                    })
                    print(f"Created user {user_id} with event {event_type}")

            except Exception as e:
                print(f"Error processing record: {str(e)}")

    return {
        'statusCode': 200,
        'body': json.dumps('Processed user personas')
    }

