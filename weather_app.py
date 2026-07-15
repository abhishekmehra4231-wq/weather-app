import requests
import json
from datetime import datetime

class WeatherApp:
    def __init__(self):
        self.geocoding_url = "https://geocoding-api.open-meteo.com/v1/search"
        self.weather_url = "https://api.open-meteo.com/v1/forecast"
        self.city_cache = {}
    
    def search_city(self, city_name):
        """Search for a city and get its coordinates"""
        try:
            params = {
                "name": city_name,
                "count": 1,
                "language": "en",
                "format": "json"
            }
            response = requests.get(self.geocoding_url, params=params)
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
    
    def get_weather(self, latitude, longitude, city_name):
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
            response = requests.get(self.weather_url, params=params)
            response.raise_for_status()
            data = response.json()
            
            return {
                "city": city_name,
                "current": data.get("current", {}),
                "daily": data.get("daily", {}),
                "timezone": data.get("timezone", "")
            }
        except Exception as e:
            print(f"Error fetching weather: {e}")
            return None
    
    def interpret_weather_code(self, code):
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
    
    def display_weather(self, weather_data):
        """Display weather information in a formatted way"""
        if not weather_data:
            print("Could not fetch weather data.")
            return
        
        current = weather_data["current"]
        daily = weather_data["daily"]
        
        print("\n" + "="*60)
        print(f"📍 WEATHER FOR {weather_data['city'].upper()}")
        print("="*60)
        
        # Current weather
        print("\n🌡️  CURRENT CONDITIONS:")
        print(f"   Temperature: {current.get('temperature_2m', 'N/A')}°C")
        print(f"   Feels like: {current.get('apparent_temperature', 'N/A')}°C")
        print(f"   Condition: {self.interpret_weather_code(current.get('weather_code', 0))}")
        print(f"   Humidity: {current.get('relative_humidity_2m', 'N/A')}%")
        print(f"   Wind Speed: {current.get('wind_speed_10m', 'N/A')} km/h")
        
        # 5-day forecast
        print("\n📅 5-DAY FORECAST:")
        print("-" * 60)
        
        if "time" in daily:
            for i in range(min(5, len(daily["time"]))):
                date = daily["time"][i]
                max_temp = daily["temperature_2m_max"][i]
                min_temp = daily["temperature_2m_min"][i]
                condition = self.interpret_weather_code(daily["weather_code"][i])
                precip = daily["precipitation_sum"][i]
                
                print(f"\n📆 {date}")
                print(f"   High: {max_temp}°C | Low: {min_temp}°C")
                print(f"   Condition: {condition}")
                print(f"   Precipitation: {precip}mm")
        
        print("\n" + "="*60 + "\n")
    
    def run(self):
        """Main application loop"""
        print("\n🌤️  Welcome to Weather App!")
        print("Get current weather and forecasts for any city.\n")
        
        while True:
            city = input("Enter city name (or 'quit' to exit): ").strip()
            
            if city.lower() == 'quit':
                print("Thank you for using Weather App! Goodbye! 👋")
                break
            
            if not city:
                print("Please enter a valid city name.\n")
                continue
            
            print("Searching for city...")
            city_data = self.search_city(city)
            
            if not city_data:
                print(f"City '{city}' not found. Please try another search.\n")
                continue
            
            print(f"Found: {city_data['name']}, {city_data['country']}")
            print("Fetching weather data...")
            
            weather_data = self.get_weather(
                city_data['latitude'],
                city_data['longitude'],
                city_data['name']
            )
            
            self.display_weather(weather_data)

if __name__ == "__main__":
    app = WeatherApp()
    app.run()
