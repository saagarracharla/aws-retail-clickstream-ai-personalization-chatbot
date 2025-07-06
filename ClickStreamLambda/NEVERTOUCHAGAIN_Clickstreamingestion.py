import json
import boto3

firehose = boto3.client('firehose')

FIELDS_TO_REMOVE = ['device_id', 'unique_id', 'platform', 'screen_width', 'viewport_height']
MAIN_STREAM = 'ClickStream-clean-partitioned'
FALLBACK_STREAM = 'PUT-S3-YCdPt'

def lambda_handler(event, context):
    try:
        records = json.loads(event['body'])
        if isinstance(records, dict):
            records = [records]  # make it a list

        main_records = []
        fallback_records = []

        for record in records:
            user_id = record.get('attributes', {}).get('userId')

            for field in FIELDS_TO_REMOVE:
                record.pop(field, None)

            data_json = json.dumps(record) + '\n'
            target = main_records if user_id else fallback_records
            target.append({'Data': data_json})

        # send to main stream
        if main_records:
            resp = firehose.put_record_batch(
                DeliveryStreamName=MAIN_STREAM,
                Records=main_records
            )
            print(f"Main stream response: {resp}")

        # send to fallback
        if fallback_records:
            resp = firehose.put_record_batch(
                DeliveryStreamName=FALLBACK_STREAM,
                Records=fallback_records
            )
            print(f"Fallback stream response: {resp}")

        return {
            'statusCode': 200,
            'body': json.dumps({'message': 'All events processed'})
        }

    except Exception as e:
        print("Lambda error:", str(e))
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
