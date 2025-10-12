import json, logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def log_event(event: str, details: dict):
    logger.info(json.dumps({"event": event, **details}))
