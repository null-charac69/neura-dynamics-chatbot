"""Tests for weather service."""
import pytest
from unittest.mock import patch, MagicMock
from src.weather_service import WeatherService


class TestWeatherService:
    """Test cases for WeatherService."""
    
    @pytest.fixture
    def weather_service(self):
        """Create a weather service instance."""
        return WeatherService(api_key="test_key")
    
    def test_initialization(self, weather_service):
        """Test weather service initialization."""
        assert weather_service.api_key == "test_key"
        assert weather_service.BASE_URL == "https://api.openweathermap.org/data/2.5/weather"
    
    @patch('requests.get')
    def test_get_weather_success(self, mock_get, weather_service):
        """Test successful weather fetch."""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "name": "London",
            "sys": {"country": "GB"},
            "main": {
                "temp": 10.5,
                "feels_like": 9.2,
                "humidity": 72,
                "pressure": 1013
            },
            "weather": [{"description": "Cloudy"}],
            "wind": {"speed": 5.2},
            "clouds": {"all": 60}
        }
        mock_get.return_value = mock_response
        
        result = weather_service.get_weather("London")
        
        assert result is not None
        assert result["city"] == "London"
        assert result["temperature"] == 10.5
        assert result["description"] == "Cloudy"
    
    @patch('requests.get')
    def test_get_weather_failure(self, mock_get, weather_service):
        """Test weather fetch failure."""
        mock_get.side_effect = Exception("API Error")
        
        result = weather_service.get_weather("London")
        
        assert result is None
    
    def test_no_api_key(self):
        """Test weather service without API key."""
        service = WeatherService(api_key="")
        result = service.get_weather("London")
        
        assert result is None
    
    def test_format_weather_response(self, weather_service):
        """Test weather response formatting."""
        weather_data = {
            "city": "London",
            "country": "GB",
            "temperature": 10.5,
            "feels_like": 9.2,
            "description": "cloudy",
            "humidity": 72,
            "pressure": 1013,
            "wind_speed": 5.2,
            "cloudiness": 60,
            "units": "metric"
        }
        
        formatted = weather_service.format_weather_response(weather_data)
        
        assert "London" in formatted
        assert "10.5°C" in formatted
        assert "72%" in formatted
    
    def test_format_weather_response_none(self, weather_service):
        """Test formatting with None data."""
        formatted = weather_service.format_weather_response(None)
        
        assert "Unable" in formatted
