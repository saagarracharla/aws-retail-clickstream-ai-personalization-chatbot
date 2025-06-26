import json
import boto3

firehose = boto3.client('firehose')

def lambda_handler(event, context):
    try:
        # Parse the incoming body as JSON
        body = json.loads(event['body'])
        
        # Ensure the data is wrapped in a single array
        if isinstance(body, list):
            aggregated_data = body
        else:
            aggregated_data = [body]
        
        # Convert the aggregated data to a single JSON array string
        formatted_data = json.dumps(aggregated_data, indent=2) + '\n'
        
        # Send the formatted data to Firehose
        response = firehose.put_record(
            DeliveryStreamName='PUT-S3-YCdPt',
            Record={'Data': formatted_data}
        )
        
        return {
            'statusCode': 200,
            'body': json.dumps('Sent to Firehose')
        }

    except Exception as e:
        print("Lambda error: ", str(e))
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }

# This updated Lambda function ensures that all incoming events are aggregated into a single JSON array
# before being sent to the Firehose delivery stream. This avoids splitting the data into multiple arrays.