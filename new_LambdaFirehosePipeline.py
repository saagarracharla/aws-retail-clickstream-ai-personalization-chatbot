import json
import boto3

firehose = boto3.client('firehose')

def lambda_handler(event, context):
    try:
        body = json.loads(event['body'])

        # Ensure the body is a list (wrap in list if it's a single dict)
        if isinstance(body, dict):
            body = [body]

        # Convert the entire list to a properly formatted JSON string
        formatted_data = json.dumps(body) + '\n'

        response = firehose.put_record(
            DeliveryStreamName='PUT-S3-YCdPt',
            Record={'Data': formatted_data}
        )

        return {
            'statusCode': 200,
            'body': json.dumps('Sent to Firehose')
        }

    except Exception as e:
        print("Lambda error:", str(e))
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
