import random

ALLOWED_CHARS = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
URL_LENGTH = 7

# Database instance will be injected
_database = None

def init_database(db_instance):
    """Initialize the database instance for this module."""
    global _database
    _database = db_instance

def generate_random_url():
    """Generate a random URL string."""
    return ''.join(random.choice(ALLOWED_CHARS) for _ in range(URL_LENGTH))

def is_unique_url(url):
    """Check if a URL is unique (not already in use)."""
    return not is_existing_url(url)

def get_new_url():
    """Generate a new unique URL."""
    while True:
        new_url = generate_random_url()
        if is_unique_url(new_url):
            return new_url

def is_valid_url(url):
    """
    Validate that a URL meets requirements:
    - 7-10 characters long
    - Contains only alphanumeric characters
    - Is unique (not already in use)
    """
    return (
        7 <= len(url) <= 10
        and is_unique_url(url)
        and all(char in ALLOWED_CHARS for char in url)
    )

def is_existing_url(url):
    """Check if a URL already exists in the database."""
    db_urls = [record[0] for record in _database.get_all_bins()]
    return url in db_urls