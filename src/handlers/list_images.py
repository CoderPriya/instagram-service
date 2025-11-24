import json, os
from src.services.image_service import ImageService
from src.utils.middleware import lambda_middleware

BUCKET = os.getenv("BUCKET_NAME", "instagram-images")
TABLE = os.getenv("TABLE_NAME", "ImageMetadata")
service = ImageService(BUCKET, TABLE)

@lambda_middleware
def lambda_handler(event, context):
    params = event.get("queryStringParameters", {}) or {}
    user_id = params.get("user_id")
    tag = params.get("tag")
    items = service.list_images(user_id, tag)
    serialized_items = [item.dict() for item in items]
    print(f"Listed {len(items)} items")
    return {"statusCode": 200, "body": json.dumps(serialized_items)}
