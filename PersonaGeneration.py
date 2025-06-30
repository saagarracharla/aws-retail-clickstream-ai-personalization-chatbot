import json
import boto3

s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('UserPersonas')

def lambda_handler(event, context):


    for record in event['Records']:
        bucket = record['s3']['bucket']['name']
        key = record['s3']['object']['key']
        
        response = s3.get_object(Bucket=bucket, Key=key)
        content = response['Body'].read().decode('utf-8')

        print("Sucess")

        print(content)



    return {
        'statusCode': 200,
        'body': json.dumps('Hello from Lambda!')
    }
