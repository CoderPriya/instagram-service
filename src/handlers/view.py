import json, os, base64
import requests  # make sure to include in requirements.txt
from src.services.image_service import ImageService
from src.utils.middleware import lambda_middleware

BUCKET = os.getenv("BUCKET_NAME", "instagram-images")
TABLE = os.getenv("TABLE_NAME", "ImageMetadata")
service = ImageService(BUCKET, TABLE)  # update ImageService to accept params

@lambda_middleware
def lambda_handler(event, context):
    try:
        params = event.get("queryStringParameters") or {}
        user_id = params.get("user_id")
        image_id = params.get("image_id")
        mode = params.get("mode", "direct")  # default = direct

        if not user_id or not image_id:
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Missing user_id or image_id"})
            }

        if mode == "presigned":
            # Step 1: generate presigned URL
            presigned = service.get_image_url(user_id, image_id)

            # Step 2: fetch image from that URL
            response = requests.get(presigned["download_url"])
            if response.status_code != 200:
                return {
                    "statusCode": 502,
                    "body": json.dumps({"error": "Failed to download image from S3"})
                }

            return {
                "statusCode": 200,
                "headers": {"Content-Type": response.headers.get("Content-Type", "application/octet-stream")},
                "body": base64.b64encode(response.content).decode("utf-8"),
                "isBase64Encoded": True
            }

        else:
            # Direct fetch from S3
            result = service.download_image(user_id, image_id)
            return {
                "statusCode": 200,
                "headers": {"Content-Type": result["content_type"]},
                "body": result["body"],
                "isBase64Encoded": True
            }

    except ValueError as ve:
        return {
            "statusCode": 404,
            "body": json.dumps({"error": str(ve)})
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }
