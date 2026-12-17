import requests

url = "https://api.open-meteo.com/v1/forecast"

params = {
    "latitude": 17.3850,
    "longitude": 78.4867,
    "current": "temperature_2m,relative_humidity_2m,wind_speed_10m"
}

response = requests.get(url, params=params)

data = response.json()

print("================================")
print("       CITYPULSE AI")
print("    HYDERABAD WEATHER")
print("================================")

print("Temperature:", data["current"]["temperature_2m"], "°C")
print("Humidity:", data["current"]["relative_humidity_2m"], "%")
print("Wind Speed:", data["current"]["wind_speed_10m"], "km/h")

print("================================")