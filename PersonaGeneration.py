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
        print("Key received from event:", key)

        try:
            response = s3.get_object(Bucket=bucket, Key=key)
            content = response['Body'].read().decode('utf-8')

            print("Success")
            print(content)
        
        except Exception as e:
            print("Error getting object from S3:", str(e))

    return {
        'statusCode': 200,
        'body': json.dumps('Hello from Lambda!')
    }
