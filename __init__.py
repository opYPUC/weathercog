from .weathercog2 import WeatherCog2


def setup(bot):
    bot.add_cog(WeatherCog2(bot))
