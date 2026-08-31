from flask import Blueprint, request, jsonify
import requests
import os

geocode_bp = Blueprint("geocode", __name__)

ORS_API_KEY = os.getenv("ORS_API_KEY")

@geocode_bp.route("/geocode", methods=["POST"])
def geocode():
    data = request.json
    location = data["location"]

    url = "https://api.openrouteservice.org/geocode/search"

    headers = {
        "Authorization": ORS_API_KEY
    }

    params = {
        "text": location
    }

    response = requests.get(url, headers=headers, params=params)
    geo_data = response.json()

    if "features" not in geo_data or len(geo_data["features"]) == 0:
        return jsonify({"error": "Location not found"}), 400

    coords = geo_data["features"][0]["geometry"]["coordinates"]

    return jsonify({
        "coordinates": coords
    })