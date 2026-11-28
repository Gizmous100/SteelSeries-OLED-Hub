import unittest
from unittest.mock import MagicMock
from src.Config import Config
from src.Weather import WeatherModule


class TestWeather(unittest.TestCase):
    def setUp(self):
        self.config = Config({"width": 128, "height": 40})
        self.prefs = MagicMock()
        self.prefs.get_preference.side_effect = lambda k: {
            "weather_city": "Warsaw",
            "weather_aqi_region": "PL",
            "oled_language": "PL",
            "use_polish_days": True,
            "weather_enabled": True
        }.get(k, None)
        self.weather = WeatherModule(self.config, self.prefs)

    def test_supported_regions_and_languages(self):
        self.assertIn("PL", WeatherModule.SUPPORTED_AQI_REGIONS)
        self.assertIn("EU", WeatherModule.SUPPORTED_AQI_REGIONS)
        self.assertIn("US", WeatherModule.SUPPORTED_AQI_REGIONS)
        self.assertIn("PL", WeatherModule.SUPPORTED_LANGUAGES)
        self.assertIn("EN", WeatherModule.SUPPORTED_LANGUAGES)
        self.assertIn("DE", WeatherModule.SUPPORTED_LANGUAGES)

    def test_weather_translations(self):
        self.assertEqual(WeatherModule.WEATHER_TRANSLATIONS["PL"]["clear"], "Bezchmurnie")
        self.assertEqual(WeatherModule.WEATHER_TRANSLATIONS["EN"]["clear"], "Clear Sky")
        self.assertEqual(WeatherModule.WEATHER_TRANSLATIONS["DE"]["clear"], "Klar")

    def test_piecewise_linear(self):
        breakpoints = [(0, 10, 0, 50), (10, 20, 50, 100)]
        self.assertEqual(WeatherModule._piecewise_linear(0, breakpoints), 0)
        self.assertEqual(WeatherModule._piecewise_linear(5, breakpoints), 25)
        self.assertEqual(WeatherModule._piecewise_linear(10, breakpoints), 50)
        self.assertEqual(WeatherModule._piecewise_linear(15, breakpoints), 75)
        self.assertEqual(WeatherModule._piecewise_linear(20, breakpoints), 100)

    def test_compute_regional_aqi_poland(self):
        self.weather.aqi_region = "PL"
        sample_data = {
            "european_aqi": 25,
            "us_aqi": 30,
            "pm2_5": 10.0,
            "pm10": 15.0,
            "nitrogen_dioxide": 20.0,
            "ozone": 30.0,
            "sulphur_dioxide": 10.0,
        }
        self.weather._compute_regional_aqi(sample_data)
        self.assertIsNotNone(self.weather.aqi)
        self.assertGreater(self.weather.aqi, 0)

    def test_compute_regional_aqi_us_and_eu(self):
        sample_data = {
            "european_aqi": 42,
            "us_aqi": 55,
        }
        self.weather.aqi_region = "US"
        self.weather._compute_regional_aqi(sample_data)
        self.assertEqual(self.weather.aqi, 55)

        self.weather.aqi_region = "EU"
        self.weather._compute_regional_aqi(sample_data)
        self.assertEqual(self.weather.aqi, 42)


if __name__ == "__main__":
    unittest.main()

