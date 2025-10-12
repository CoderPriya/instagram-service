import json, base64
from src.handlers.upload import lambda_handler as upload_handler
from src.handlers.list_images import lambda_handler as list_handler
from src.handlers.view import lambda_handler as view_handler
from src.handlers.delete import lambda_handler as delete_handler

class TestImageLifecycle:

    def setup_class(self):
        self.user_id = "test-user"
        self.tags = ["unit-test"]
        self.fake_image = base64.b64encode(b"fake-image-bytes").decode("utf-8")
        self.uploaded_image_id = None

    def test_1_upload_image(self):
        event = {"body": json.dumps({"user_id": self.user_id, "image_base64": self.fake_image, "tags": self.tags})}
        response = upload_handler(event, None)
        body = json.loads(response["body"])
        self.__class__.uploaded_image_id = body["image_id"]
        assert response["statusCode"] == 201

    def test_2_list_images(self):
        event = {"queryStringParameters": {"user_id": self.user_id}}
        response = list_handler(event, None)
        items = json.loads(response["body"])
        assert any(item["image_id"] == self.uploaded_image_id for item in items)

    def test_3_view_image(self):
        event = {"pathParameters": {"id": self.uploaded_image_id}}
        response = view_handler(event, None)
        body = json.loads(response["body"])
        assert base64.b64decode(body["image_base64"]) == b"fake-image-bytes"

    def test_4_delete_image(self):
        event = {"pathParameters": {"id": self.uploaded_image_id}, "queryStringParameters": {"user_id": self.user_id}}
        response = delete_handler(event, None)
        body = json.loads(response["body"])
        assert body["message"] == "Deleted"
