import json
import boto3
import datetime
import uuid

s3 = boto3.client('s3')
BUCKET_NAME = 'clickstream-data-saagar-125667709386'

def lambda_handler(event, context):
    try:
        records = json.loads(event['body'])
        if isinstance(records, dict):
            records = [records]

        for record in records:
            # Remove unwanted fields
            fields_to_remove = ['device_id', 'unique_id', 'platform', 'screen_width', 'viewport_height']
            for field in fields_to_remove:
                record.pop(field, None)

            # Create S3 key with timestamp partitioning
            now = datetime.datetime.utcnow()
            s3_key = f"clickstream-data/year={now.year}/month={now.month:02d}/day={now.day:02d}/hour={now.hour:02d}/{uuid.uuid4()}.json"
            
            # Write directly to S3
            s3.put_object(
                Bucket=BUCKET_NAME,
                Key=s3_key,
                Body=json.dumps(record),
                ContentType='application/json'
            )
            
            print(f"✅ Wrote record to S3: {s3_key}")

        return {
            'statusCode': 200,
            'headers': {
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'POST, OPTIONS'
            },
            'body': json.dumps('All events stored successfully')
        }

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return {
            'statusCode': 500,
            'headers': {
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'POST, OPTIONS'
            },
            'body': json.dumps({'error': str(e)})
        }
