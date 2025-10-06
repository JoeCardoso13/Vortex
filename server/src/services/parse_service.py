from flask import Request
from datetime import datetime
from typing import Dict, Any

def parse(req: Request) -> Dict[str, Any]:
    """
    Parse an incoming Flask request into a structured format for storage.

    Args:
        req: Flask request object

    Returns:
        dict: Parsed request data including method, headers, body, etc.
    """
    # Extract basic request info
    method = req.method if req.method else "UNKNOWN"

    # Limit body size to prevent memory issues (max 10MB)
    MAX_BODY_SIZE = 10 * 1024 * 1024  # 10MB
    try:
        body = req.get_data(as_text=True)
        if len(body) > MAX_BODY_SIZE:
            body = body[:MAX_BODY_SIZE] + "... [truncated]"
    except Exception:
        body = "[Unable to parse body]"

    timestamp = datetime.now().isoformat()

    # Convert headers to dict, filtering out sensitive headers
    SENSITIVE_HEADERS = {'authorization', 'cookie', 'x-api-key'}
    headers = {
        k: v for k, v in dict(req.headers).items()
        if k.lower() not in SENSITIVE_HEADERS
    }

    # Convert query params to dict (request.args is already dict-like)
    query_params = dict(req.args)

    # Get full path with query string (Flask provides this built-in)
    # Strip leading '?' if present
    full_path = req.full_path.rstrip('?') if req.full_path.endswith('?') else req.full_path

    # Limit path length
    if len(full_path) > 2048:
        full_path = full_path[:2048] + "... [truncated]"

    # Extract bin URL from path (first segment after /)
    path_parts = req.path.split('/')
    bin_url = path_parts[1] if len(path_parts) > 1 and path_parts[1] else ''

    return {
        "method": method,
        "timestamp": timestamp,
        "path": full_path,
        "headers": headers,
        "query_params": query_params,
        "body": body,
        "bin_url": bin_url
    }