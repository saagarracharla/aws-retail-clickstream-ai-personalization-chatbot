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

