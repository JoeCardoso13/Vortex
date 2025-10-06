from flask import Flask, jsonify, Blueprint, request
from src.utilities import url_generator

api = Blueprint('api', __name__, url_prefix='/api')

# Database instance will be injected from app.py
database = None

def init_database(db_instance):
    """Initialize the database instance for this module."""
    global database
    database = db_instance

@api.get("/bins/generate")
def generate_bin_url():
  return url_generator.get_new_url()

@api.get("/bins")
def get_all_bins():
    bins = database.get_all_bins()
    return jsonify(bins)
   
@api.post("/bins")
def create_new_bin():
    data = request.get_json()
    requested_url = data.get('url')
    if (url_generator.is_valid_url(requested_url)):
        new_bin = database.create_bin(requested_url)
        return jsonify(new_bin)
    elif (url_generator.is_existing_url(requested_url)):
        return jsonify('That URL is already in use.'), 400
    else:
        return jsonify("Invalid URL. Must be 7-10 characters using only characters 0-9 and a-Z.")

@api.get("/bins/<string:bin_url>/requests")
def get_bin_requests(bin_url):
    if (url_generator.is_existing_url(bin_url)):
        requests = database.get_bin_requests(bin_url)
        return jsonify(requests)
    else:
        return jsonify("Invalid URL. Bin not found."), 400
    
@api.delete("/bins/<string:bin_url>")
def delete_bin(bin_url):
    if (url_generator.is_existing_url(bin_url)):
        result = database.delete_bin(bin_url)
        return {}
    else:
        return jsonify("Invalid URL. Bin not found."), 400

@api.delete("/bins/<string:bin_url>/requests/all")
def burn_bin_requests(bin_url):
    if (url_generator.is_existing_url(bin_url)):
        database.delete_bin_requests(bin_url)
        return {}
    else:
        return jsonify("Invalid URL. Bin not found."), 400
