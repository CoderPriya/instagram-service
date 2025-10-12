import json, time
from src.utils.logging_utils import log_event
from pydantic import ValidationError

def lambda_middleware(handler):
    def wrapper(event, context):
        start = time.time()
        try:
            request_id = getattr(context, "aws_request_id", "local")
            event["request_id"] = request_id

            response = handler(event, context)

            latency = round((time.time() - start) * 1000, 2)
            log_event("lambda.success", {"function": handler.__name__, "latency_ms": latency})
            return response

        except ValidationError as ve:
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "ValidationError", "details": ve.errors()})
            }
        except Exception as e:
            latency = round((time.time() - start) * 1000, 2)
            log_event("lambda.error", {"function": handler.__name__, "error": str(e), "latency_ms": latency})
            return {"statusCode": 500, "body": json.dumps({"error": "InternalServerError"})}
    return wrapper
