import requests
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("TOMTOM_API_KEY")

if not API_KEY:
    print("TomTom API key not found in .env file")
    raise SystemExit

url = "https://api.tomtom.com/traffic/services/4/flowSegmentData/absolute/10/json"

params = {
    "point": "17.3850,78.4867",
    "key": API_KEY
}

print("================================")
print("       CITYPULSE AI")
print("    TRAFFIC MONITORING")
print("================================")

try:
    response = requests.get(url, params=params, timeout=20)

    if response.status_code == 200:

        data = response.json()
        traffic = data["flowSegmentData"]

        current_speed = traffic["currentSpeed"]
        free_flow_speed = traffic["freeFlowSpeed"]

        print("Location: Hyderabad")
        print("Current Speed:", current_speed, "km/h")
        print("Free Flow Speed:", free_flow_speed, "km/h")
        print("Traffic Confidence:", traffic["confidence"])

        if free_flow_speed > 0:
            congestion = (1 - current_speed / free_flow_speed) * 100
            congestion = max(0, min(100, congestion))

            print("Estimated Congestion:", round(congestion, 2), "%")

            if congestion >= 60:
                print("Traffic Status: Heavy")
            elif congestion >= 30:
                print("Traffic Status: Moderate")
            else:
                print("Traffic Status: Low")

    else:
        print("API Error:", response.status_code)
        print(response.text[:500])

except requests.RequestException as error:
    print("Connection Error:", error)

print("================================")