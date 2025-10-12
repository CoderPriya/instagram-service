import json, os
from src.services.image_service import ImageService
from src.utils.middleware import lambda_middleware

BUCKET = os.getenv("BUCKET_NAME", "instagram-images")
TABLE = os.getenv("TABLE_NAME", "ImageMetadata")
service = ImageService(BUCKET, TABLE)


@lambda_middleware
def lambda_handler(event, context):
    try:
        # Get image_id from path params
        path_params = event.get("pathParameters") or {}
        image_id = path_params.get("id")

        # Get user_id from query params
        params = event.get("queryStringParameters", {}) or {}
        user_id = params.get("user_id")

        if not image_id or not user_id:
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Missing required user_id or image_id"})
            }

        service.delete_image(user_id, image_id)

        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({
                "message": f"Image {image_id} deleted for user {user_id}"
            })
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }
