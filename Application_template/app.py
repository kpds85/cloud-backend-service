import boto3
import pymysql
import os
import json
from botocore.exceptions import ClientError

def lambda_handler(event, context):
    secret_arn = os.environ['SECRET_ARN']
    region_name = os.environ['AWS_REGION']

    # 1. Fetch Secret from Secrets Manager
    session = boto3.session.Session()
    client = session.client(service_name='secretsmanager', region_name=region_name)

    try:
        get_secret_value_response = client.get_secret_value(SecretId=secret_arn)
    except ClientError as e:
        return {"error": f"Could not retrieve secret: {e}"}

    # 2. Parse the JSON string into a Dictionary
    secret = json.loads(get_secret_value_response['SecretString'])
    
    # Values depend on how you stored them in the secret (usually 'username' and 'password')
    db_user = secret.get('username', 'admin') 
    db_pass = secret.get('password')
    db_host = os.environ['DB_HOST'] # Host is usually an env var, not in the secret

    # 3. Connect to RDS
    try:
        conn = pymysql.connect(
            host=db_host,
            user=db_user,
            password=db_pass,
            connect_timeout=5
        )
        return {"status": "SUCCESS: Connected to RDS using Secrets Manager!"}
    except Exception as e:
        return {"status": f"FAILED: {str(e)}"}

    # --- 3. TEST S3 ACCESS (Via Gateway Endpoint) ---
    try:
        s3 = boto3.client('s3')
        bucket = os.environ['S3_BUCKET_NAME']
        # We test access by trying to list the bucket contents
        # This will only work if the VPC Route Table has the S3 Endpoint entry
        s3.list_objects_v2(Bucket=bucket, MaxKeys=1)
        results['s3_status'] = f"SUCCESS: Private access to {bucket} verified"
    except Exception as e:
        results['s3_status'] = f"FAILED S3: {str(e)}"

    return {
        'statusCode': 200,
        'results': results
    }