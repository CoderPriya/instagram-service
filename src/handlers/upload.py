import json
import base64
import cgi
from io import BytesIO
from src.services.image_service import ImageService
from src.config.settings import settings

service = ImageService(settings.bucket_name, settings.table_name)

def lambda_handler(event, context):
    try:
        # ✅ Content-Type check
        headers = event.get("headers") or {}
        content_type = headers.get("content-type") or headers.get("Content-Type")
        if not content_type or not content_type.startswith("multipart/form-data"):
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Content-Type must be multipart/form-data"})
            }

        # ✅ Decode body (binary-safe)
        body_bytes = (
            base64.b64decode(event["body"])
            if event.get("isBase64Encoded")
            else event["body"].encode("utf-8")
        )

        # ✅ Parse multipart with cgi.FieldStorage
        fs = cgi.FieldStorage(
            fp=BytesIO(body_bytes),
            environ={
                "REQUEST_METHOD": "POST",
                "CONTENT_TYPE": content_type,
                "CONTENT_LENGTH": str(len(body_bytes)),
            },
            keep_blank_values=True,
        )

        forms, files = {}, {}
        for key in fs.keys():
            field = fs[key]
            if isinstance(field, list):  # multiple fields with same name
                values = [f.value if not f.filename else f for f in field]
                if field[0].filename:  # file list
                    files[key] = values
                else:  # form list
                    forms[key] = values
            else:
                if field.filename:  # single file
                    files[key] = field
                else:  # single form field
                    forms[key] = field.value

        # ✅ Validate required fields
        if "metadata" not in forms:
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Missing required field 'user_id'"})
            }
        if "file" not in files:
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Missing required file 'image'"})
            }

        # ✅ Call service
        metadata = service.upload_image(forms, files)

        return {
            "statusCode": 201,
            "body": json.dumps(metadata)
        }

    except Exception as e:
        return {
            "statusCode": 400,
            "body": json.dumps({"error": str(e)})
        }
