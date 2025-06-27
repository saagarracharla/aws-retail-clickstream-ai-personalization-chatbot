import json
import boto3

firehose = boto3.client('firehose')


def lambda_handler(event, context):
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

# This Lambda function receives an event, extracts the body, formats it as JSON,
# and sends it to a Firehose delivery stream named 'PUT-S3-YCdPt'.
# If successful, it returns a 200 status code; if an error occurs, it returns
# a 500 status code with the error message.
# Ensure that the Lambda function has the necessary permissions to write to the Firehose stream.
# The Firehose stream should be configured to deliver data to the desired S3 bucket.
    