import requests

url = "https://air-quality-api.open-meteo.com/v1/air-quality"

params = {
    "latitude": 17.3850,
    "longitude": 78.4867,
    "current": "pm10,pm2_5"
}

response = requests.get(url, params=params)

data = response.json()

print("================================")
print("       CITYPULSE AI")
print("  AIR QUALITY MONITORING")
print("================================")

print("PM2.5:", data["current"]["pm2_5"], "µg/m³")
print("PM10:", data["current"]["pm10"], "µg/m³")

print("================================")