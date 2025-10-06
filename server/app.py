from flask import Flask, jsonify, request
from flask_cors import CORS
from src.utilities import url_generator
from src.services.database_service import DatabaseService
from src.services.parse_service import parse
from src import api_router
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# Single shared database instance
database = DatabaseService()

# Inject database instance into modules
api_router.init_database(database)
url_generator.init_database(database)

app.register_blueprint(api_router.api)

@app.route("/<string:url>", methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'OPTIONS', 'HEAD'])
@app.route("/<string:url>/<path:subpath>", methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'OPTIONS', 'HEAD'])
def write_request(url, subpath=None):
    db_urls = [wrap[0] for wrap in database.get_paths()]
    if url in db_urls:
        payload = parse(request)
        database.write_req(payload)
        return "200 OK"
    else:
        return "No action performed"

@app.route("/")
def index():
    get_new_url()
    return "Hello, world!"

if __name__ == "__main__":
    debug = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    port = int(os.getenv('FLASK_PORT', '5003'))
    app.run(debug=debug, port=port)
