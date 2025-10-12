from pydantic import BaseModel
from typing import List

class UploadRequest(BaseModel):
    user_id: str
    image_base64: str
    tags: List[str] = []

class UploadResponse(BaseModel):
    image_id: str
    user_id: str
    tags: List[str]
    created_at: str
