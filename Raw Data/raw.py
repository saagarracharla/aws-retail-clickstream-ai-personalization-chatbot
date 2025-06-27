import json
import boto3

firehose = boto3.client('firehose')


def lambda_handler(event, context):
    print("RAW DATA:", event['body'])
    try:
        body = json.loads(event['body'])
        formatted_data = json.dumps(body, indent = 2) + '\n'
        response = firehose.put_record(
            DeliveryStreamName='PUT-S3-YCdPt',
            Record={'Data': formatted_data}
        )
        return {
            'statusCode': 200,
            'body': json.dumps('Sent to Firehose')
        }

    except Exception as e:
        print("Lambda error: " , str(e))
        return{
            'statusCode' : 500,
            'body' : json.dumps({'error': str(e)})
        }
