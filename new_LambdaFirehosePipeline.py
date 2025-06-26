import json
import boto3
from datetime import datetime

firehose = boto3.client('firehose')

def lambda_handler(event, context):
    try:
        # Parse the incoming data
        body = json.loads(event['body'])
        
        # Extract user ID from the data
        # Looking at your S3 data, it's in body['attributes']['userId']
        user_id = body['attributes']['userId']
        timestamp = datetime.fromtimestamp(body['timestamp']/1000).strftime('%Y-%m-%d-%H')
        
        # Create a key that organizes data by user ID and timestamp
        # Format: userId/YYYY-MM-DD-HH/data.json
        key = f"user_{user_id}/{timestamp}/clickstream.json"
        
        # Format the data
        formatted_data = json.dumps(body, indent=2) + '\n'
        
        # Send to Firehose with partition key
        response = firehose.put_record(
            DeliveryStreamName='PUT-S3-YCdPt',
            Record={
                'Data': formatted_data,
                'PartitionKeys': {
                    'userId': str(user_id),
                    'year': timestamp.split('-')[0],
                    'month': timestamp.split('-')[1],
                    'day': timestamp.split('-')[2],
                    'hour': timestamp.split('-')[3]
                }
            }
        )
        
        return {
            'statusCode': 200,
            'body': json.dumps('Data sent to Firehose')
        }

    except Exception as e:
        print("Lambda error: ", str(e))
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
