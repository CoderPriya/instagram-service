import os
from typing import Optional

class Settings:
    def __init__(self):
        # Defaults work for AWS, env overrides for LocalStack/dev
        self.region = os.getenv("AWS_REGION", "us-east-1")
        self.endpoint_url: Optional[str] = os.getenv("AWS_ENDPOINT_URL")  # None in prod
        self.bucket_name = os.getenv("BUCKET_NAME", "instagram-images")
        self.table_name = os.getenv("TABLE_NAME", "ImageMetadata")
        #self.max_file_size = 5242880

settings = Settings()
