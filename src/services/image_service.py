import boto3
import uuid
import json
import base64
from PIL import Image
from datetime import datetime
from boto3.dynamodb.conditions import Attr
from botocore.config import Config
from typing import Optional, List, Dict
from src.models.image import ImageMetadata
from src.config.settings import settings
import os


class ImageService:
    def __init__(self, bucket_name: str, table_name: str):
        self.s3 = boto3.client(
            "s3",
            region_name=settings.region,
            endpoint_url=settings.endpoint_url,
            aws_access_key_id="test",
            aws_secret_access_key="test",
            config=Config(s3={"addressing_style": "path"})
        )
        self.dynamodb = boto3.resource(
            "dynamodb",
            region_name=settings.region,
            endpoint_url=settings.endpoint_url
        )
        self.bucket_name = settings.bucket_name
        self.table = self.dynamodb.Table(settings.table_name)
        self.max_file_size = 5242880

    def _validate_multipart_data(self, forms: Dict, files: Dict):
        """
        Validate multipart form-data (metadata + file).
        forms: dict of form fields
        files: dict of file objects from cgi.FieldStorage
        """
        if "file" not in files or "metadata" not in forms:
            raise ValueError("Missing file or metadata in request")
        
        file_data = files["file"]
        # Validate type (only images allowed)
        if not file_data.filename or not file_data.type.startswith("image/"):
            raise ValueError("Invalid file name or content type")
        # Validate size (reset pointer after check)
        file_data.file.seek(0, 2)  # move to end
        file_size = file_data.file.tell()
        file_data.file.seek(0)

        if file_size > self.max_file_size:
            raise ValueError(f"File size {file_size} exceeds limit {self.max_file_size}")

        # Parse metadata JSON
        try:
            metadata_json = json.loads(forms["metadata"])
        except Exception as e:
            raise ValueError(f"Invalid metadata JSON: {str(e)}")

        return metadata_json, file_data
        


    def upload_image(self, forms: Dict, files: Dict) -> Dict:

        metadata_json, file_data = self._validate_multipart_data(forms, files)

        user_id = metadata_json.get("user_id")
        tags = metadata_json.get("tags", [])
        caption = metadata_json.get("caption")

        # Extract extra file metadata and enrich
        file_name = file_data.filename
        ext = os.path.splitext(file_name)[1] or ".jpg"

        image_id = str(uuid.uuid4())
        key = f"{user_id}/{image_id}{ext}"

        
        content_type = file_data.type
        file_data.file.seek(0, 2)
        file_size = file_data.file.tell()
        file_data.file.seek(0)

        # Extract resolution using Pillow
        try:
            img = Image.open(file_data.file)
            resolution = f"{img.width}x{img.height}"
            file_data.file.seek(0) 
        except Exception:
            resolution = None

        # Upload file to S3
        #self.s3.upload_fileobj(file_data.file, self.bucket_name, key)
        print(f"The file is uploded to s3 key = {key}")

        # Save metadata
        metadata = ImageMetadata(
            user_id=user_id,
            image_id=image_id,
            s3_key=key,
            file_name=file_name,
            content_type=content_type,
            file_size=file_size,
            resolution=resolution,
            tags=tags,
            caption=caption,
            status="COMPLETED",
            uploaded_at=datetime.utcnow().isoformat()
        )

        self.table.put_item(Item=metadata.dict())

        return {"message": "Upload successful", 
                "image_id": image_id, 
                "s3_key": key, 
                "url": f"http://localhost:4566/{self.bucket_name}/{key}"
                }

    def list_images(self, user_id: Optional[str] = None, tag: Optional[str] = None) -> List[ImageMetadata]:
        """
        List images with optional filtering by user_id and tag.
        """
        scan_kwargs: Dict = {}

        # Filtering by user_id (DynamoDB condition expression)
        if user_id:
            scan_kwargs["FilterExpression"] = Attr("user_id").eq(user_id)

        # Fetch items from DynamoDB
        items = self.table.scan(**scan_kwargs).get("Items", [])

        # Optional tag filtering (client-side, since tags is a list)
        if tag:
            items = [i for i in items if tag in i.get("tags", [])]

        # Map DynamoDB items → ImageMetadata models
        return [ImageMetadata(**i) for i in items]

    def get_image_url(self, user_id: str, image_id: str, expires_in: int = 300) -> Dict:
        """
        Generate a presigned download URL for an image.
        Dynamically fetches the correct file extension from DynamoDB.
        """
        # Lookup metadata in DynamoDB to get the stored S3 key
        response = self.table.get_item(Key={"user_id": user_id, "image_id": image_id})
        item = response.get("Item")
        if not item:
            raise ValueError(f"Image {image_id} not found for user {user_id}")

        key = item["s3_key"]

        # Generate presigned URL
        url = self.s3.generate_presigned_url(
            "get_object",
            Params={"Bucket": self.bucket_name, "Key": key},
            ExpiresIn=expires_in,
        )
        return {"download_url": url}
    
    def download_image(self, user_id: str, image_id: str) -> Dict:
        """
        Download the image directly from S3 and return as base64 (for API Gateway binary responses).
        """
        response = self.table.get_item(Key={"user_id": user_id, "image_id": image_id})
        item = response.get("Item")
        if not item:
            raise ValueError(f"Image {image_id} not found for user {user_id}")

        key = item["s3_key"]
        content_type = item.get("content_type", "application/octet-stream")

        s3_object = self.s3.get_object(Bucket=self.bucket_name, Key=key)
        image_bytes = s3_object["Body"].read()

        return {
            "content_type": content_type,
            "body": base64.b64encode(image_bytes).decode("utf-8"),
        }

    def delete_image(self, user_id: str, image_id: str) -> None:
        """
        Delete image from S3 and DynamoDB.
        Ensures correct file extension is used by looking up metadata first.
        """
        # Lookup metadata to find stored S3 key
        response = self.table.get_item(Key={"user_id": user_id, "image_id": image_id})
        item = response.get("Item")
        if not item:
            raise ValueError(f"Image {image_id} not found for user {user_id}")

        key = item["s3_key"]

        # Delete from S3
        self.s3.delete_object(Bucket=self.bucket_name, Key=key)

        # Delete metadata
        self.table.delete_item(Key={"user_id": user_id, "image_id": image_id})