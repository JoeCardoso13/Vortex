from flask import request
from datetime import datetime

def parse(req):
    """
    Parse an incoming Flask request into a structured format for storage.

    Args:
        req: Flask request object

    Returns:
        dict: Parsed request data including method, headers, body, etc.
    """
    # Extract basic request info
    method = req.method
    body = req.get_data(as_text=True)
    timestamp = datetime.now().isoformat()

    # Convert headers to dict
    headers = dict(req.headers)

    # Convert query params to dict (request.args is already dict-like)
    query_params = dict(req.args)

    # Get full path with query string (Flask provides this built-in)
    # Strip leading '?' if present
    full_path = req.full_path.rstrip('?') if req.full_path.endswith('?') else req.full_path

    # Extract bin URL from path (first segment after /)
    bin_url = req.path.split('/')[1] if len(req.path.split('/')) > 1 else ''

    return {
        "method": method,
        "timestamp": timestamp,
        "path": full_path,
        "headers": headers,
        "query_params": query_params,
        "body": body,
        "bin_url": bin_url
    }