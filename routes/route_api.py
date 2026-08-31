from flask import Blueprint, request, jsonify
import requests
import os
from dotenv import load_dotenv

load_dotenv()

route_bp = Blueprint("routes", __name__)

ORS_API_KEY = os.getenv("ORS_API_KEY")


@route_bp.route("/get_routes", methods=["POST"])
def get_routes():

    try:
        data = request.json
        start = data["start"]
        end = data["end"]

        url = "https://api.openrouteservice.org/v2/directions/driving-car"

        headers = {
            "Authorization": ORS_API_KEY,
            "Content-Type": "application/json"
        }

        body = {
            "coordinates": [start, end],
            "alternative_routes": {
                "target_count": 3,
                "weight_factor": 1.4,
                "share_factor": 0.6
            }
        }

        # Call ORS
        response = requests.post(url, json=body, headers=headers)

        routes_data = response.json()
        print("ORS RESPONSE:", routes_data)

        # Handle ORS error
        if "routes" not in routes_data:
            return jsonify({
                "error": "Routing failed",
                "details": routes_data
            })

        predicted_mileage = 18  # temporary until ML model integrated

        best_index = 0
        lowest_co2 = float("inf")

        # Calculate CO2 for every route
        for i, route in enumerate(routes_data["routes"]):

            distance_km = route["summary"]["distance"] / 1000

            fuel_used = distance_km / predicted_mileage

            co2 = fuel_used * 2.31  # petrol emission constant

            route["co2"] = round(co2, 3)

            # Find best eco route
            if co2 < lowest_co2:
                lowest_co2 = co2
                best_index = i

        # Add eco route index
        routes_data["best_route"] = best_index

        return jsonify(routes_data)

    except Exception as e:
        print("ROUTE ERROR:", e)

        return jsonify({
            "error": "Route calculation failed"
        }), 500