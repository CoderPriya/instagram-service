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

    class Config:
        extra = "forbid"
