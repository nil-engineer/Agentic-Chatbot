import urllib.parse

import aiohttp

from src.chatbot.settings import settings


async def fetch_weather_data(location: str):
    api_key = settings.weather_api_key
    encoded_location = urllib.parse.quote(location)
    api_url = f"https://api.weatherapi.com/v1/current.json?key={api_key}&q={encoded_location}&aqi=no"
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
        async with session.get(api_url) as response:
            if not response.ok:
                raise RuntimeError(f"Error fetching weather data: {response.reason}")

            return await response.json()
