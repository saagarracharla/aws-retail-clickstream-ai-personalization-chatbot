import json
import boto3

s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('UserPersonas')

def lambda_handler(event, context):
    # Step 1: Get the S3 bucket and object key from the event
    bucket = event['Records'][0]['s3']['bucket']['name']
    key = event['Records'][0]['s3']['object']['key']
    
    # Step 2: Read the S3 object
    response = s3.get_object(Bucket=bucket, Key=key)
    content = response['Body'].read().decode('utf-8')
    
    # Step 3: Each file may contain multiple JSON lines
    for line in content.strip().splitlines():
        try:
            data = json.loads(line)
            attributes = data.get('attributes', {})
            user_id = attributes.get('userId')
            
            # Basic check
            if not user_id:
                continue

            item = {
                'userId': user_id,
                'firstName': attributes.get('firstName'),
                'lastName': attributes.get('lastName'),
                'age': attributes.get('age'),
                'gender': attributes.get('gender'),
                'persona': attributes.get('persona'),
            }

            # Step 4: Store in DynamoDB (will overwrite if exists)
            table.put_item(Item=item)
            print(f"Stored user {user_id} in DynamoDB.")
        
        except Exception as e:
            print(f"Failed to process line: {line}")
            print(str(e))
