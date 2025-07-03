
import json
import boto3

firehose = boto3.client('firehose')

FIELDS_TO_REMOVE = ['device_id', 'unique_id', 'platform', 'screen_width', 'viewport_height']
MAIN_STREAM = 'ClickStream-clean-partitioned'
FALLBACK_STREAM = 'PUT-S3-YCdPt'

def lambda_handler(event, context):
    failed = []

    try:
        records = json.loads(event['body'])
        if isinstance(records, dict):
            records = [records]

        for record in records:
            user_id = record.get('attributes', {}).get('userId')

            for field in FIELDS_TO_REMOVE:
                record.pop(field, None)

            data_json = json.dumps(record, indent=2) + '\n'

            try:
                if user_id:
                    print("Sending to main stream for userId:", user_id)
                    firehose.put_record(
                        DeliveryStreamName=MAIN_STREAM,
                        Record={'Data': data_json}
                    )
                else:
                    print("Missing userId — sending to fallback stream")
                    firehose.put_record(
                        DeliveryStreamName=FALLBACK_STREAM,
                        Record={'Data': data_json}
                    )

            except Exception as firehose_err:
                print("put_record failed:", str(firehose_err))
                failed.append({'record': record, 'error': str(firehose_err)})

        if failed:
            return {
                'statusCode': 500,
                'body': json.dumps({'failed_records': failed})
            }
        else:
            return {
                'statusCode': 200,
                'body': json.dumps('All events sent successfully')
            }

    except Exception as e:
        print("Lambda-level error:", str(e))
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }







import json
import boto3

firehose = boto3.client('firehose')

FIELDS_TO_REMOVE = ['device_id', 'unique_id', 'platform', 'screen_width', 'viewport_height']
MAIN_STREAM = 'ClickStream-clean-partitioned'
FALLBACK_STREAM = 'ClickStream-fallback'

def lambda_handler(event, context):
    failed = []

    try:
        records = json.loads(event['body'])
        if isinstance(records, dict):
            records = [records]

        for record in records:
            user_id = record.get('attributes', {}).get('userId')

            for field in FIELDS_TO_REMOVE:
                record.pop(field, None)

            data_json = json.dumps(record) + '\n'

            try:
                if user_id:
                    print("✅ Sending to main stream for userId:", user_id)
                    firehose.put_record(
                        DeliveryStreamName=MAIN_STREAM,
                        Record={'Data': data_json}
                    )
                else:
                    print("⚠️ Missing userId — sending to fallback stream")
                    firehose.put_record(
                        DeliveryStreamName=FALLBACK_STREAM,
                        Record={'Data': data_json}
                    )

            except Exception as firehose_err:
                print("🔥 put_record failed:", str(firehose_err))
                failed.append({'record': record, 'error': str(firehose_err)})

        if failed:
            return {
                'statusCode': 500,
                'body': json.dumps({'failed_records': failed})
            }
        else:
            return {
                'statusCode': 200,
                'body': json.dumps('All events sent successfully')
            }

    except Exception as e:
        print("❌ Lambda-level error:", str(e))
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }






import json
import boto3

firehose = boto3.client('firehose')

FIELDS_TO_REMOVE = ['device_id', 'unique_id', 'platform', 'screen_width', 'viewport_height']
MAIN_STREAM = 'ClickStream-clean-partitioned'
FALLBACK_STREAM = 'PUT-S3-YCdPt'

def lambda_handler(event, context):
    failed = []

    try:
        records = json.loads(event['body'])

        if isinstance(records, dict):
            records = [records]  # Ensure it's a list

        for record in records:
            user_id = record.get('attributes', {}).get('userId')

            for field in FIELDS_TO_REMOVE:
                record.pop(field, None)

            # Ensure each record is one-line JSON for easier S3 parsing
            data_json = json.dumps(record) + '\n'

            try:
                target_stream = MAIN_STREAM if user_id else FALLBACK_STREAM
                print(f"Sending to {'main' if user_id else 'fallback'} stream for userId: {user_id}")

                firehose.put_record(
                    DeliveryStreamName=target_stream,
                    Record={'Data': data_json}
                )

            except Exception as firehose_err:
                print("put_record failed:", str(firehose_err))
                failed.append({'record': record, 'error': str(firehose_err)})

        if failed:
            return {
                'statusCode': 500,
                'body': json.dumps({'failed_records': failed})
            }
        else:
            return {
                'statusCode': 200,
                'body': json.dumps('All events sent successfully')
            }

    except Exception as e:
        print("Lambda-level error:", str(e))
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
