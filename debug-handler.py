"""
Debug handler to log the exact event structure from Function URL
"""
import json
import logging

log = logging.getLogger()
log.setLevel(logging.INFO)

def handler(event, context):
    """Log everything and return 200"""
    
    # Log the entire event
    log.info(f"EVENT: {json.dumps(event)}")
    
    # Log specific fields
    log.info(f"Keys: {list(event.keys())}")
    log.info(f"Headers: {event.get('headers', {})}")
    log.info(f"Body: {event.get('body', '')}")
    
    return {
        "statusCode": 200,
        "body": json.dumps({"ok": True, "message": "Debug handler received"})
    }
