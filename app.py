from flask import Flask, render_template, jsonify, request
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
import requests
import os
import uuid

from database import create_tables, add_report, get_reports

load_dotenv()

app = Flask(__name__)

app.config["UPLOAD_FOLDER"] = "static/uploads"
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

LAT = 17.3850
LON = 78.4867

create_tables()


@app.route("/")
def home():
    return render_template("index.html")

@app.route("/officers")
def officers():
    return render_template("officers.html")

# LIVE CITY DATA
@app.route("/api/city-data")
def city_data():

    data = {
        "weather": {},
        "air_quality": {},
        "traffic": {}
    }

    # WEATHER
    try:
        response = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": LAT,
                "longitude": LON,
                "current": "temperature_2m,relative_humidity_2m,wind_speed_10m"
            },
            timeout=10
        )
        response.raise_for_status()
        current = response.json()["current"]

        data["weather"] = {
            "temperature": current["temperature_2m"],
            "humidity": current["relative_humidity_2m"],
            "wind": current["wind_speed_10m"]
        }

    except Exception as error:
        data["weather"] = {"error": str(error)}

    # AIR QUALITY
    try:
        response = requests.get(
            "https://air-quality-api.open-meteo.com/v1/air-quality",
            params={
                "latitude": LAT,
                "longitude": LON,
                "current": "pm2_5,pm10"
            },
            timeout=10
        )
        response.raise_for_status()
        current = response.json()["current"]

        data["air_quality"] = {
            "pm25": current["pm2_5"],
            "pm10": current["pm10"]
        }

    except Exception as error:
        data["air_quality"] = {"error": str(error)}

    # TRAFFIC
    try:
        api_key = os.getenv("TOMTOM_API_KEY")

        if not api_key:
            raise ValueError("TomTom API key missing")

        response = requests.get(
            "https://api.tomtom.com/traffic/services/4/flowSegmentData/absolute/10/json",
            params={
                "point": f"{LAT},{LON}",
                "key": api_key
            },
            timeout=10
        )

        response.raise_for_status()

        flow = response.json()["flowSegmentData"]

        speed = flow["currentSpeed"]
        free_speed = flow["freeFlowSpeed"]

        congestion = 0

        if free_speed > 0:
            congestion = max(
                0,
                min(100, (1 - speed / free_speed) * 100)
            )

        data["traffic"] = {
            "current_speed": speed,
            "free_speed": free_speed,
            "congestion": round(congestion, 2)
        }

    except Exception as error:
        data["traffic"] = {"error": str(error)}

    return jsonify(data)


# GET CITIZEN REPORTS
@app.route("/api/reports", methods=["GET"])
def reports():
    return jsonify(get_reports())


# SUBMIT CITIZEN REPORT
@app.route("/api/report", methods=["POST"])
def submit_report():

    category = request.form.get("category", "").strip()
    description = request.form.get("description", "").strip()
    latitude = request.form.get("latitude")
    longitude = request.form.get("longitude")
    image = request.files.get("image")

    allowed_categories = [
        "Pothole",
        "Damaged Road",
        "Garbage",
        "Waterlogging",
        "Broken Streetlight",
        "Water Leakage"
    ]

    if category not in allowed_categories:
        return jsonify({"error": "Invalid category"}), 400

    try:
        latitude = float(latitude)
        longitude = float(longitude)

        if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
            raise ValueError("Invalid coordinates")

    except (TypeError, ValueError):
        return jsonify({"error": "Valid location is required"}), 400

    if image and image.filename:
        extension = os.path.splitext(image.filename)[1].lower()

        if extension not in [".jpg", ".jpeg", ".png", ".webp"]:
            return jsonify({"error": "Upload JPG, PNG or WEBP images only"}), 400

        filename = secure_filename(str(uuid.uuid4()) + extension)
        image.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
    else:
        filename = None

    add_report(category, description, latitude, longitude, filename)

    return jsonify({
        "message": "Report submitted successfully!"
    }), 201


@app.route("/map")
def show_map():
    return app.send_static_file("city_map.html")


if __name__ == "__main__":
    app.run(debug=True)