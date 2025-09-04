import discord
from discord.ext import commands, tasks
import httpx
import os
from dotenv import load_dotenv
import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

filehandler = logging.FileHandler("logs/weather_logs.log",encoding="utf-8")

formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s","%Y-%m-%d|%H:%M,%S")
filehandler.setFormatter(formatter)

logger.addHandler(filehandler)

load_dotenv()
TOKEN = os.getenv("WEATHER_TOKEN")
print(TOKEN)

WEATHER_CHANNEL_ID = 1403805545999237191

class WeatherCog2(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.API_KEY = TOKEN
        self.BASE_URL = "http://api.openweathermap.org/data/2.5/weather"
        self.weather_message = None
        self.update_weather.start()

    def cog_unload(self):
        self.update_weather.cancel()

    async def fetch_weather(self, city: str):
        async with httpx.AsyncClient() as client:
            params = {
                'q': city,
                'appid': self.API_KEY,
                'units': 'metric',
                'lang': 'ru'
            }
            response = await client.get(self.BASE_URL, params=params)
            return response.json()

    def create_weather_embed(self, data):
        temp = data["main"]["temp"]
        feels_like = data["main"]["feels_like"]
        humidity = data["main"]["humidity"]
        wind_speed = data["wind"]["speed"]
        description = data["weather"][0]["description"].capitalize()
        city_name = data["name"]

        embed = discord.Embed(
            title=f"Погода в {city_name}",
            description=f"**{description}**",
            color=0x3498db
        )
        embed.add_field(name="Температура", value=f"{temp}°C (ощущается как {feels_like}°C)")
        embed.add_field(name="Влажность", value=f"{humidity}%")
        embed.add_field(name="Ветер", value=f"{wind_speed} м/с")
        embed.set_footer(text="Данные от OpenWeatherMap")
        return embed

    @tasks.loop(minutes=1)
    async def update_weather(self):
        await self.bot.wait_until_ready()
        channel = self.bot.get_channel(WEATHER_CHANNEL_ID)
        if not channel:
            print("Канал с погодой не найден!")
            return

        data = await self.fetch_weather("Тула")
        if data.get("cod") != 200:
            print("Ошибка получения данных погоды")
            return

        embed = self.create_weather_embed(data)

        try:
            if self.weather_message is None:
                self.weather_message = await channel.send(embed=embed)
            else:
                await self.weather_message.edit(embed=embed)
            logger.debug("Обновление эмбеда")
        except discord.HTTPException as e:
            print(f"Ошибка при обновлении сообщения: {e}")

    @update_weather.before_loop
    async def before_update_weather(self):
        await self.bot.wait_until_ready()

