import boto3, os
from src.utils.logging_utils import log_event

class S3Client:
    def __init__(self, bucket: str, endpoint=None):
        self.bucket = bucket
        endpoint_url = endpoint or os.getenv("AWS_ENDPOINT", None)
        self.client = boto3.client("s3", endpoint_url=endpoint_url)

    def put_file(self, key: str, data: bytes):
        self.client.put_object(Bucket=self.bucket, Key=key, Body=data)
        log_event("s3.put", {"bucket": self.bucket, "key": key})

    def get_file(self, key: str) -> bytes:
        obj = self.client.get_object(Bucket=self.bucket, Key=key)
        return obj["Body"].read()

    def delete_file(self, key: str):
        self.client.delete_object(Bucket=self.bucket, Key=key)
        log_event("s3.delete", {"bucket": self.bucket, "key": key})
