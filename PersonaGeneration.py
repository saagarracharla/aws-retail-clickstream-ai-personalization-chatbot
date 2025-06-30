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
        for line in content.strip().split('\n'):
            if not line.strip():
                continue  # skip empty lines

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
                        'userId': user_id,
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





No older events at this moment. 
Retry
2025-06-30T14:22:30.495-04:00
INIT_START Runtime Version: python:3.13.v48 Runtime Version ARN: arn:aws:lambda:us-east-1::runtime:f10b100a00b6c2fc7052100b08a13d8c6dc4176c7c01a522d2fb9c948bab31f0
2025-06-30T14:22:31.220-04:00
START RequestId: 0c6dce1f-3449-46b5-bf78-99a3c780adfe Version: $LATEST
2025-06-30T14:22:31.220-04:00
Bucket: saagar-clickstream-data
2025-06-30T14:22:31.220-04:00
Key received from event: userId=112/ClickStream-clean-partitioned-9-2025-06-30-14-20-51-18f3ed7b-6bc6-338d-93fd-ed922bbf8222.json
2025-06-30T14:22:31.545-04:00
Success
2025-06-30T14:22:31.545-04:00
{
2025-06-30T14:22:31.545-04:00
"event_type": "product_exposure",
2025-06-30T14:22:31.545-04:00
"event_id": "0ac491c8-4c96-4d66-ae23-d9981cf223c2",
2025-06-30T14:22:31.545-04:00
"app_id": "shopping",
2025-06-30T14:22:31.545-04:00
"timestamp": 1751307649065,
2025-06-30T14:22:31.545-04:00
"host_name": "localhost",
2025-06-30T14:22:31.545-04:00
"locale": "en-US",
2025-06-30T14:22:31.545-04:00
"system_language": "en",
2025-06-30T14:22:31.545-04:00
"country_code": "US",
2025-06-30T14:22:31.545-04:00
"zone_offset": -14400000,
2025-06-30T14:22:31.545-04:00
"make": "Gecko",
2025-06-30T14:22:31.545-04:00
"screen_height": 982,
2025-06-30T14:22:31.545-04:00
"viewport_width": 1261,
2025-06-30T14:22:31.545-04:00
"sdk_name": "aws-solution-clickstream-sdk",
2025-06-30T14:22:31.545-04:00
"sdk_version": "0.12.1",
2025-06-30T14:22:31.545-04:00
"items": [
2025-06-30T14:22:31.545-04:00
{
2025-06-30T14:22:31.545-04:00
"id": "b84db397-022a-4cc2-a4ad-b8c320a51d04",
2025-06-30T14:22:31.545-04:00
"name": "Sparkling Silver Swirl CZ Earrings",
2025-06-30T14:22:31.545-04:00
"category": "jewelry",
2025-06-30T14:22:31.545-04:00
"price": 99.99
2025-06-30T14:22:31.545-04:00
}
2025-06-30T14:22:31.545-04:00
],
2025-06-30T14:22:31.545-04:00
"user": {
2025-06-30T14:22:31.545-04:00
"_user_first_touch_timestamp": {
2025-06-30T14:22:31.545-04:00
"value": 1751039143300,
2025-06-30T14:22:31.545-04:00
"set_timestamp": 1751039143300
2025-06-30T14:22:31.545-04:00
},
2025-06-30T14:22:31.545-04:00
"_user_id": {
2025-06-30T14:22:31.545-04:00
"value": "104",
2025-06-30T14:22:31.545-04:00
"set_timestamp": 1751039143300
2025-06-30T14:22:31.545-04:00
}
2025-06-30T14:22:31.545-04:00
},
2025-06-30T14:22:31.545-04:00
"attributes": {
2025-06-30T14:22:31.545-04:00
"currency": "USD",
2025-06-30T14:22:31.545-04:00
"event_category": "category_detail_rank",
2025-06-30T14:22:31.545-04:00
"value": 99.99,
2025-06-30T14:22:31.545-04:00
"userId": "112",
2025-06-30T14:22:31.545-04:00
"username": "user112",
2025-06-30T14:22:31.545-04:00
"email": "laura.davis@example.com",
2025-06-30T14:22:31.545-04:00
"firstName": "Laura",
2025-06-30T14:22:31.545-04:00
"lastName": "Davis",
2025-06-30T14:22:31.545-04:00
"gender": "F",
2025-06-30T14:22:31.545-04:00
"age": 24,
2025-06-30T14:22:31.545-04:00
"persona": "outdoors_instruments_groceries",
2025-06-30T14:22:31.545-04:00
"_traffic_source_source": "amazon",
2025-06-30T14:22:31.545-04:00
"_traffic_source_medium": "cpc",
2025-06-30T14:22:31.545-04:00
"_traffic_source_campaign": "summer_promotion",
2025-06-30T14:22:31.545-04:00
"_traffic_source_campaign_id": "summer_promotion_01",
2025-06-30T14:22:31.545-04:00
"_traffic_source_term": "running_shoes",
2025-06-30T14:22:31.545-04:00
"_traffic_source_content": "banner_ad_1",
2025-06-30T14:22:31.545-04:00
"_traffic_source_clid": "amazon_ad_123",
2025-06-30T14:22:31.545-04:00
"_traffic_source_clid_platform": "amazon_ads",
2025-06-30T14:22:31.545-04:00
"_session_id": "d2c805e4-20250630-172952041",
2025-06-30T14:22:31.545-04:00
"_session_start_timestamp": 1751304592041,
2025-06-30T14:22:31.545-04:00
"_session_duration": 3057024,
2025-06-30T14:22:31.545-04:00
"_session_number": 20,
2025-06-30T14:22:31.545-04:00
"_page_title": "Retail Demo Store",
2025-06-30T14:22:31.545-04:00
"_page_url": "http://localhost:8080/category/jewelry",
2025-06-30T14:22:31.545-04:00
"_latest_referrer": "http://localhost:8080/product/8d03a031-ad51-490a-8a4f-53ca16629600?feature=category_detail_rank",
2025-06-30T14:22:31.545-04:00
"_latest_referrer_host": "localhost:8080"
2025-06-30T14:22:31.545-04:00
}
2025-06-30T14:22:31.545-04:00
}
2025-06-30T14:22:31.545-04:00
{
2025-06-30T14:22:31.545-04:00
"event_type": "product_exposure",
2025-06-30T14:22:31.545-04:00
"event_id": "5d40a6cf-d715-406e-a28d-45dc5e7a89e7",
2025-06-30T14:22:31.545-04:00
"app_id": "shopping",
2025-06-30T14:22:31.545-04:00
"timestamp": 1751307649066,
2025-06-30T14:22:31.545-04:00
"host_name": "localhost",
2025-06-30T14:22:31.545-04:00
"locale": "en-US",
2025-06-30T14:22:31.545-04:00
"system_language": "en",
2025-06-30T14:22:31.545-04:00
"country_code": "US",
2025-06-30T14:22:31.545-04:00
"zone_offset": -14400000,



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
                        'userId': user_id,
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

