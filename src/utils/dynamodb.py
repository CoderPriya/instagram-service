import boto3, os
from src.utils.logging_utils import log_event

class DynamoClient:
    def __init__(self, table: str, endpoint=None):
        self.table_name = table
        endpoint_url = endpoint or os.getenv("AWS_ENDPOINT", None)
        self.resource = boto3.resource("dynamodb", endpoint_url=endpoint_url)
        self.table = self.resource.Table(table)

    def put_item(self, item: dict):
        self.table.put_item(Item=item)
        log_event("dynamodb.put", {"image_id": item["image_id"]})

    def scan(self):
        return self.table.scan()["Items"]

    def delete_item(self, key: dict):
        self.table.delete_item(Key=key)
        log_event("dynamodb.delete", {"image_id": key.get("image_id", "unknown")})