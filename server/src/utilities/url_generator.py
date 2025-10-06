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
    return ''.join([random.choice(ALLOWED_CHARS) for i in range(URL_LENGTH)])

def is_unique_url(url):
    return not is_existing_url(url)

def get_new_url():
    while (True):
        new_url = generate_random_url()
        if (is_unique_url(new_url)):
            return new_url
        else:
            continue

def is_valid_url(url):
    return (len(url) >= 7) and (len(url) < 10) and (is_unique_url(url)) and all([chars in ALLOWED_CHARS for chars in url])

def is_existing_url(url):
    db_urls = [record[0] for record in _database.get_all_bins()]

    if url in db_urls:
        return True
    else:
        return False