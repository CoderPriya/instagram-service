# Instagram-Service
Scalable image upload, storage, and metadata management using AWS Lambda, API Gateway, S3, and DynamoDB — fully runnable on LocalStack for local development.


## 📋 Overview

This project implements a **serverless backend module** inspired by Instagram’s media upload system.  
It allows users to upload, view, list, and delete images with captions and tags.  
All image files are stored in **S3**, and metadata is persisted in **DynamoDB**.  
The app can run both **locally via LocalStack** and in **AWS Lambda**.

## 🏗️ Architecture

API Gateway → Lambda Handlers → ImageService
├── S3 (stores images)
└── DynamoDB (stores metadata)


### Components

| Directory | Description |
|------------|-------------|
| `src/handlers/` | Lambda function handlers (`upload.py`, `list.py`, `view.py`, `delete.py`) |
| `src/services/image_service.py` | Core service logic for image validation, upload, and metadata persistence |
| `src/models/image.py` | Pydantic model for `ImageMetadata` |
| `src/config/settings.py` | Environment configuration (region, endpoints, etc.) |
| `docker-compose.yml` | LocalStack environment definition |
| `tests/` | Unit tests for handlers and service layer |

---

## ⚙️ Tech Stack

- **Language**: Python 3.9+
- **Serverless Platform**: AWS Lambda + API Gateway
- **Local Development**: LocalStack
- **Storage**:
  - S3 (for image files)
  - DynamoDB (for metadata)
- **Libraries**:
  - `boto3`
  - `pydantic`
  - `Pillow`
  - `python-magic` (optional MIME check)
  - `pytest`

---

## 🧠 Features

✅ Upload images using `multipart/form-data`  
✅ Validate file size, MIME type, and image resolution  
✅ Auto-generate UUID and S3 key per upload  
✅ Store metadata (caption, tags, file info) in DynamoDB  
✅ Retrieve presigned URLs for secure downloads  
✅ List and filter images by user or tag  
✅ Delete images and metadata atomically  
✅ Works 100% locally via LocalStack  

---

## 🧩 Metadata Model

**`src/models/image.py`**

```python
from pydantic import BaseModel, Field
from typing import List, Optional

class ImageMetadata(BaseModel):
    user_id: str
    image_id: str
    s3_key: str
    file_name: str
    content_type: str
    file_size: int
    resolution: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    caption: Optional[str] = None
    status: str
    uploaded_at: str

```
#🚀 Getting Started
```
**1️⃣ Clone & Setup**
git clone https://github.com/<your-username>/instagram-service.git
cd instagram-service

```

**2️⃣ Start LocalStack**
`docker-compose up -d`

**3️⃣ Install Dependencies**
`pip install -r requirements.txt`


#4️⃣ Create AWS Resources (LocalStack)
**✅ Create S3 Bucket**

``aws --endpoint-url=http://localhost:4566 s3 mb s3://instagram-images``

**✅ Create DynamoDB Table**
```
aws --endpoint-url=http://localhost:4566 dynamodb create-table \
  --table-name ImageMetadata \
  --attribute-definitions \
      AttributeName=user_id,AttributeType=S \
      AttributeName=image_id,AttributeType=S \
      AttributeName=status,AttributeType=S \
      AttributeName=uploaded_at,AttributeType=S \
  --key-schema \
      AttributeName=user_id,KeyType=HASH \
      AttributeName=image_id,KeyType=RANGE \
  --global-secondary-indexes '[
    {
      "IndexName": "status-index",
      "KeySchema": [
        {"AttributeName": "status", "KeyType": "HASH"},
        {"AttributeName": "uploaded_at", "KeyType": "RANGE"}
      ],
      "Projection": {"ProjectionType": "ALL"},
      "ProvisionedThroughput": {"ReadCapacityUnits": 5, "WriteCapacityUnits": 5}
    }
  ]' \
  --billing-mode PAY_PER_REQUEST
```
**🌐 API Endpoints**

------------------------------------------------------------------------------
| Endpoint       | Method   | Description                                    |
| -------------- | -------- | ---------------------------------------------- |
| `/upload`      | `POST`   | Upload an image with metadata                  |
| `/list`        | `GET`    | List images (optionally filter by user or tag) |
| `/view`        | `GET`    | View or download image via presigned URL       |
| `/delete/{id}` | `DELETE` | Delete an image and its metadata               |
------------------------------------------------------------------------------



**📤 Upload Example (multipart/form-data)**
```
  curl -X POST \
    -F "file=@/home/user/Downloads/image.jpg" \
    -F 'metadata={"user_id": "u123", "tags": ["travel","food"], "caption": "Lunch in Goa"}' \
    http://localhost:4566/restapis/<api_id>/local/_user_request_/upload

Response:
  {
    "message": "Upload successful",
    "image_id": "4e9b0f8a-521a-4a7c-8b6a-93a7d5cdd8c9",
    "url": "http://localhost:4566/instagram-images/u123/4e9b0f8a-...jpg",
    "resolution": "1920x1080"
  }
```

**📄 List Images**
```
  curl "http://localhost:4566/restapis/<api_id>/local/_user_request_/list?user_id=u123&tag=travel"

Response:
  {
    "images": [
      {
        "user_id": "u123",
        "image_id": "4e9b0f8a-...",
        "caption": "Lunch in Goa",
        "tags": ["travel", "food"],
        "status": "COMPLETED",
        "uploaded_at": "2025-10-12T17:20:15.123Z"
      }
    ]
  }
```
**📥 View / Download Image**
```
  curl "http://localhost:4566/restapis/<api_id>/local/_user_request_/view?user_id=u123&image_id=4e9b0f8a-...&mode=presigned"

**Response: **
  {
    "download_url": "http://localhost:4566/instagram-images/u123/...jpg?X-Amz-Signature=..."
  }
````
**🗑️ Delete Image**
```
  curl -X DELETE \
    "http://localhost:4566/restapis/<api_id>/local/_user_request_/delete/4e9b0f8a-... ?user_id=u123"

**Response:**

{
  "message": "Image 4e9b0f8a-... deleted for user u123"
}

```

**🧪 Unit Tests**
```
Run tests with:  pytest tests/
```

**💡 Future Enhancements**
1. Add user authentication (Cognito / JWT)
2. Async image resizing & thumbnail generation
3. Store EXIF data
4. Add pagination in list API
5. Integrate CloudFront for CDN distribution
