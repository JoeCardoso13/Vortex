from flask import Flask, jsonify, Blueprint, request, Response
from src.utilities import url_generator
from typing import Union, Tuple, Optional, Any
import logging

logger = logging.getLogger(__name__)

api = Blueprint('api', __name__, url_prefix='/api')

# Database instance will be injected from app.py
database: Optional[Any] = None

def init_database(db_instance: Any) -> None:
    """Initialize the database instance for this module."""
    global database
    database = db_instance

@api.get("/bins/generate")
def generate_bin_url():
  return url_generator.get_new_url()

@api.get("/bins")
def get_all_bins():
    try:
        bins = database.get_all_bins()
        return jsonify(bins)
    except Exception as e:
        logger.error(f"Error fetching all bins: {str(e)}", exc_info=True)
        return jsonify({"error": "Failed to fetch bins"}), 500
   
@api.post("/bins")
def create_new_bin():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400

        requested_url = data.get('url')
        if not requested_url:
            return jsonify({"error": "URL is required"}), 400

        if (url_generator.is_valid_url(requested_url)):
            new_bin = database.create_bin(requested_url)
            return jsonify(new_bin)
        elif (url_generator.is_existing_url(requested_url)):
            return jsonify({"error": "That URL is already in use."}), 400
        else:
            return jsonify({"error": "Invalid URL. Must be 7-10 characters using only characters 0-9 and a-Z."}), 400
    except Exception as e:
        logger.error(f"Error creating bin: {str(e)}", exc_info=True)
        return jsonify({"error": "Failed to create bin"}), 500

@api.get("/bins/<string:bin_url>/requests")
def get_bin_requests(bin_url):
    try:
        if (url_generator.is_existing_url(bin_url)):
            requests = database.get_bin_requests(bin_url)
            return jsonify(requests)
        else:
            return jsonify({"error": "Invalid URL. Bin not found."}), 404
    except Exception as e:
        logger.error(f"Error fetching requests for bin {bin_url}: {str(e)}", exc_info=True)
        return jsonify({"error": "Failed to fetch requests"}), 500
    
@api.delete("/bins/<string:bin_url>")
def delete_bin(bin_url):
    try:
        if (url_generator.is_existing_url(bin_url)):
            result = database.delete_bin(bin_url)
            return {}
        else:
            return jsonify({"error": "Invalid URL. Bin not found."}), 404
    except Exception as e:
        logger.error(f"Error deleting bin {bin_url}: {str(e)}", exc_info=True)
        return jsonify({"error": "Failed to delete bin"}), 500

@api.delete("/bins/<string:bin_url>/requests/all")
def burn_bin_requests(bin_url):
    try:
        if (url_generator.is_existing_url(bin_url)):
            database.delete_bin_requests(bin_url)
            return {}
        else:
            return jsonify({"error": "Invalid URL. Bin not found."}), 404
    except Exception as e:
        logger.error(f"Error deleting requests for bin {bin_url}: {str(e)}", exc_info=True)
        return jsonify({"error": "Failed to delete requests"}), 500
