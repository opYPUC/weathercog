import discord
from discord.ext import commands
import aiohttp
import json
import os
from dotenv import load_dotenv
from discord.ext import tasks

load_dotenv()
TOKEN = os.getenv("WEATHER_TOKEN")
print(TOKEN)

class WeatherCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.API_KEY = TOKEN
        self.BASE_URL = "http://api.openweathermap.org/data/2.5/weather"

    @commands.command(name="погода", aliases=["weather"])
    async def weather(self, ctx, *, city: str):
        try:
            async with aiohttp.ClientSession() as session:
                params = {
                    'q': city,
                    'appid': self.API_KEY,
                    'units': 'metric',
                    'lang': 'ru'
                }
                async with session.get(self.BASE_URL, params=params) as response:
                    data = await response.json()
            if data.get("cod") != 200:
                await ctx.send(f"Город не найден!")
                return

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
            await ctx.send(embed=embed)

        except Exception:
            await ctx.send("Произошла ошибка при запросе погоды.")

def setup(bot):
    bot.add_cog(WeatherCog(bot))