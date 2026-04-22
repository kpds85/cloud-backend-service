def handler(event, context):
    print("Lambda triggered! S3 and RDS connectivity logic goes here.")
    return {"statusCode": 200, "body": "Success"}