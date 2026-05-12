from datetime import date

import boto3
import pymysql
import os
import json
from botocore.exceptions import ClientError

def handler(event, context):
    # Initialize results dictionary
    results = {}
    
    secret_arn = os.environ['SECRET_ARN']
    region_name = os.environ.get('AWS_REGION', 'us-east-1')
    db_host = os.environ['DB_HOST']
    bucket = os.environ['S3_BUCKET_NAME']
    db_name = os.environ['DB_NAME']

    # 1. Fetch Secret from Secrets Manager
    session = boto3.session.Session()
    client = session.client(service_name='secretsmanager', region_name=region_name)

    try:
        get_secret_value_response = client.get_secret_value(SecretId=secret_arn)
        secret = json.loads(get_secret_value_response['SecretString'])
        db_user = secret.get('username', 'admin') 
        db_pass = secret.get('password')
    except Exception as e:
        return {"statusCode": 500, "error": f"Secret Retrieval Failed: {str(e)}"}

    # 2. Connect to RDS
    try:
        conn = pymysql.connect(
            host=db_host,
            user=db_user,
            password=db_pass,
            database=db_name,
            connect_timeout=5
        )
        results['db_status'] = f"SUCCESS: Connected to database '{db_name}' on {db_host} as user '{db_user}' at timestamp {date.today()} "
        conn.close()
    except Exception as e:
        results['db_status'] = f"FAILED RDS: {str(e)}"

    # 3. TEST S3 ACCESS
    try:
        s3 = boto3.client('s3')
        s3.list_objects_v2(Bucket=bucket, MaxKeys=1)
        results['s3_status'] = f"SUCCESS: Private access to {bucket} verified"
    except Exception as e:
        results['s3_status'] = f"FAILED S3: {str(e)}"

    return {
        'statusCode': 200,
        'headers': {
            'Content-Type': 'application/json'
        },
        'body': json.dumps(results)
    }
