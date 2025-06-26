import json
import boto3

firehose = boto3.client('firehose')

FIELDS_TO_REMOVE = ['device_id', 'unique_id', 'platform', 'screen_width', 'viewport_height']

def lambda_handler(event, context):
    try:
        # Parse the incoming array of events
        records = json.loads(event['body'])

        # Ensure it's a list
        if isinstance(records, dict):
            records = [records]

        for record in records:
            user_id = record.get('attributes', {}).get('userId')
            if not user_id:
                print("Skipping record without userId:", record)
                continue

            # Remove unwanted fields (top-level only)
            for field in FIELDS_TO_REMOVE:
                record.pop(field, None)

            # Send to Firehose
            firehose.put_record(
                DeliveryStreamName='clickstream-clean-partitioned',
                Record={'Data': json.dumps(record) + '\n'}
            )

        return {
            'statusCode': 200,
            'body': json.dumps('All events sent to Firehose')
        }

    except Exception as e:
        print("Lambda error:", str(e))
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
