import random
from typing import Optional

ALLOWED_CHARS = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
URL_LENGTH = 7

# Database instance will be injected
_database: Optional[object] = None

def init_database(db_instance: object) -> None:
    """Initialize the database instance for this module."""
    global _database
    _database = db_instance

def generate_random_url() -> str:
    """Generate a random URL string."""
    return ''.join(random.choice(ALLOWED_CHARS) for _ in range(URL_LENGTH))

def is_unique_url(url: str) -> bool:
    """Check if a URL is unique (not already in use)."""
    return not is_existing_url(url)

def get_new_url() -> str:
    """Generate a new unique URL."""
    while True:
        new_url = generate_random_url()
        if is_unique_url(new_url):
            return new_url

def is_valid_url(url: str) -> bool:
    """
    Validate that a URL meets requirements:
    - 7-10 characters long
    - Contains only alphanumeric characters
    - Is unique (not already in use)
    """
    # Check if url is a string and not None/empty
    if not url or not isinstance(url, str):
        return False

    return (
        7 <= len(url) <= 10
        and is_unique_url(url)
        and all(char in ALLOWED_CHARS for char in url)
    )

def is_existing_url(url: str) -> bool:
    """Check if a URL already exists in the database."""
    if not url or not isinstance(url, str):
        return False

    db_urls = [record[0] for record in _database.get_all_bins()]
    return url in db_urls