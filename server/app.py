from flask import Flask, jsonify, request
from flask_cors import CORS
from src.utilities import url_generator
from src.services.database_service import DatabaseService
from src.services.parse_service import parse
from src import api_router
import os
import logging
from dotenv import load_dotenv

load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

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
    try:
        db_urls = [wrap[0] for wrap in database.get_all_bins()]
        if url in db_urls:
            payload = parse(request)
            database.write_req(payload)
            logger.info(f"Request logged for bin: {url}")
            return "200 OK"
        else:
            logger.debug(f"Request to non-existent bin: {url}")
            return "No action performed", 404
    except Exception as e:
        logger.error(f"Error processing request for bin {url}: {str(e)}", exc_info=True)
        return "Internal server error", 500

@app.route("/")
def index():
    """Health check endpoint."""
    return jsonify({
        "service": "Vortex Request Bin",
        "status": "running",
        "version": "0.1.0"
    })

if __name__ == "__main__":
    debug = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    port = int(os.getenv('FLASK_PORT', '5003'))

    logger.info(f"Starting Vortex Request Bin server on port {port}")
    logger.info(f"Debug mode: {debug}")

    app.run(debug=debug, port=port)
