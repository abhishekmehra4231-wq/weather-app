from flask import Flask, render_template, jsonify, request
import requests
import json

app = Flask(__name__)

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

def search_city(city_name):
    """Search for a city and get its coordinates"""
    try:
        params = {
            "name": city_name,
            "count": 1,
            "language": "en",
            "format": "json"
        }
        response = requests.get(GEOCODING_URL, params=params)
        response.raise_for_status()
        data = response.json()
        
        if "results" in data and len(data["results"]) > 0:
            result = data["results"][0]
            return {
                "name": result["name"],
                "country": result.get("country", ""),
                "latitude": result["latitude"],
                "longitude": result["longitude"]
            }
        return None
    except Exception as e:
        print(f"Error searching city: {e}")
        return None

def get_weather(latitude, longitude):
    """Fetch weather data for given coordinates"""
    try:
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
            "hourly": "temperature_2m,weather_code",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum",
            "temperature_unit": "celsius",
            "wind_speed_unit": "kmh",
            "timezone": "auto"
        }
        response = requests.get(WEATHER_URL, params=params)
        response.raise_for_status()
        data = response.json()
        
        return {
            "current": data.get("current", {}),
            "daily": data.get("daily", {}),
            "timezone": data.get("timezone", "")
        }
    except Exception as e:
        print(f"Error fetching weather: {e}")
        return None

def interpret_weather_code(code):
    """Convert WMO weather code to human-readable description"""
    codes = {
        0: "Clear sky",
        1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
        45: "Foggy", 48: "Foggy (deposits)",
        51: "Light drizzle", 53: "Moderate drizzle", 55: "Heavy drizzle",
        61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
        71: "Slight snow", 73: "Moderate snow", 75: "Heavy snow",
        77: "Snow grains",
        80: "Slight rain showers", 81: "Moderate rain showers", 82: "Violent rain showers",
        85: "Slight snow showers", 86: "Heavy snow showers",
        95: "Thunderstorm", 96: "Thunderstorm with hail", 99: "Thunderstorm with hail"
    }
    return codes.get(code, "Unknown")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/weather', methods=['GET'])
def get_weather_api():
    city = request.args.get('city', '').strip()
    
    if not city:
        return jsonify({"error": "City name required"}), 400
    
    # Search for city
    city_data = search_city(city)
    if not city_data:
        return jsonify({"error": f"City '{city}' not found"}), 404
    
    # Get weather data
    weather_data = get_weather(city_data['latitude'], city_data['longitude'])
    if not weather_data:
        return jsonify({"error": "Could not fetch weather data"}), 500
    
    current = weather_data["current"]
    daily = weather_data["daily"]
    
    # Prepare forecast data
    forecast = []
    if "time" in daily:
        for i in range(min(5, len(daily["time"]))):
            forecast.append({
                "date": daily["time"][i],
                "max_temp": daily["temperature_2m_max"][i],
                "min_temp": daily["temperature_2m_min"][i],
                "condition": interpret_weather_code(daily["weather_code"][i]),
                "precipitation": daily["precipitation_sum"][i],
                "weather_code": daily["weather_code"][i]
            })
    
    # Prepare hourly data for today
    hourly = []
    if "time" in weather_data.get("hourly", {}):
        hourly_time = weather_data["hourly"]["time"]
        hourly_temp = weather_data["hourly"]["temperature_2m"]
        hourly_code = weather_data["hourly"]["weather_code"]
        
        # Get today's hourly data
        from datetime import datetime, timedelta
        now = datetime.now()
        today = now.strftime("%Y-%m-%d")
        
        for i, time_str in enumerate(hourly_time):
            if time_str.startswith(today) and len(hourly) < 12:  # Get 12 hours from now
                time_obj = datetime.fromisoformat(time_str)
                if time_obj >= now:
                    hourly.append({
                        "time": time_obj.strftime("%H:%M"),
                        "temperature": round(hourly_temp[i]),
                        "condition": interpret_weather_code(hourly_code[i]),
                        "weather_code": hourly_code[i]
                    })
    
    return jsonify({
        "success": True,
        "city": city_data['name'],
        "country": city_data['country'],
        "current": {
            "temperature": current.get('temperature_2m'),
            "feels_like": current.get('apparent_temperature'),
            "condition": interpret_weather_code(current.get('weather_code', 0)),
            "humidity": current.get('relative_humidity_2m'),
            "wind_speed": current.get('wind_speed_10m'),
            "weather_code": current.get('weather_code', 0)
        },
        "hourly": hourly,
        "forecast": forecast
    })

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') != 'production'
    
    print("🌤️  Weather App is running!")
    print(f"Open your browser and go to: http://localhost:{port}")
    app.run(debug=debug, host='0.0.0.0', port=port)
