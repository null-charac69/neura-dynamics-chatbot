"""Weather API integration module."""
import logging
from typing import Dict, Any, Optional
import requests
from src.config import settings

logger = logging.getLogger(__name__)


class WeatherService:
    """Service for fetching weather data from OpenWeatherMap API."""
    
    BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
    
    def __init__(self, api_key: str = None):
        """Initialize weather service.
        
        Args:
            api_key: OpenWeatherMap API key
        """
        self.api_key = api_key or settings.openweather_api_key
        if not self.api_key:
            logger.warning("OpenWeatherMap API key not configured")
    
    def get_weather(self, city: str, units: str = "metric") -> Optional[Dict[str, Any]]:
        """Fetch weather data for a city.
        
        Args:
            city: City name
            units: Temperature units (metric, imperial, standard)
            
        Returns:
            Weather data dictionary or None if request fails
        """
        if not self.api_key:
            logger.error("Cannot fetch weather: API key not configured")
            return None
        
        try:
            params = {
                "q": city,
                "appid": self.api_key,
                "units": units
            }
            response = requests.get(self.BASE_URL, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            # Extract relevant fields
            weather_info = {
                "city": data.get("name"),
                "country": data.get("sys", {}).get("country"),
                "temperature": data.get("main", {}).get("temp"),
                "feels_like": data.get("main", {}).get("feels_like"),
                "humidity": data.get("main", {}).get("humidity"),
                "pressure": data.get("main", {}).get("pressure"),
                "description": data.get("weather", [{}])[0].get("description"),
                "wind_speed": data.get("wind", {}).get("speed"),
                "cloudiness": data.get("clouds", {}).get("all"),
                "units": units
            }
            
            logger.info(f"Successfully fetched weather for {city}")
            return weather_info
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching weather data: {str(e)}")
            return None
    
    def format_weather_response(self, weather_data: Dict[str, Any]) -> str:
        """Format weather data into a readable string.
        
        Args:
            weather_data: Weather information dictionary
            
        Returns:
            Formatted weather string
        """
        if not weather_data:
            return "Unable to fetch weather data."
        
        units = weather_data.get("units", "metric")
        temp_unit = "°C" if units == "metric" else "°F"
        wind_unit = "m/s" if units == "metric" else "mph"
        
        weather_str = f"""
Weather Report for {weather_data.get('city')}, {weather_data.get('country')}:
- Temperature: {weather_data.get('temperature')}{temp_unit} (feels like {weather_data.get('feels_like')}{temp_unit})
- Condition: {weather_data.get('description', 'Unknown').title()}
- Humidity: {weather_data.get('humidity')}%
- Pressure: {weather_data.get('pressure')} hPa
- Wind Speed: {weather_data.get('wind_speed')} {wind_unit}
- Cloud Coverage: {weather_data.get('cloudiness')}%
        """
        return weather_str.strip()
