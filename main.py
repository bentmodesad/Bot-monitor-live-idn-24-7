import os
import json
import asyncio
import discord
from discord.ext import commands
from dotenv import load_dotenv
import logging

load_dotenv()

# Config
with open('config.json', 'r') as f:
    CONFIG = json.load(f)

# Logging
logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix=CONFIG['bot']['prefix'], intents=intents)

# Commands from fragments
@bot.command(name='lives')
async def check_lives(ctx):
    from utils.api import JKT48API
    from utils.embed import create_live_embed
    api = JKT48API()
    lives = await api.get_live_members()
    embed = create_live_embed(lives)
    await ctx.send(embed=embed)

@bot.command(name='schedule')
async def today_schedule(ctx):
    from utils.api import JKT48API
    api = JKT48API()
    schedule = await api.get_schedule()
    embed = discord.Embed(title="📅 JKT48 Schedule Today", color=0x00ff00)
    for event in schedule:
        embed.add_field(name=event['time'], value=f"{event['event']} - {event['venue']}", inline=False)
    await ctx.send(embed=embed)

@bot.event
async def on_ready():
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name=CONFIG['bot']['activity']
        )
    )
    log.info(f'🤖 {bot.user} is online! Loading cogs...')

async def load_cogs():
    cogs = [
        'cogs.favorites',
        'cogs.stats',
        'cogs.music',
        'cogs.notifications',
        'cogs.live'
    ]
    for cog in cogs:
        try:
            await bot.load_extension(cog)
            log.info(f'✅ Loaded {cog}')
        except Exception as e:
            log.error(f'❌ Failed {cog}: {e}')

async def main():
    async with bot:
        await load_cogs()
        TOKEN = os.getenv('MTI3ODY2NTE5ODQyOTAxNjE2NQ.GMhwTy.SQMCgaWdi-98U_7qhQnNL_IgeEx6XVH71JXJ_Q')
        if TOKEN:
            await bot.start(TOKEN)
        else:
            log.error("No DISCORD_TOKEN in .env")

if __name__ == '__main__':
    asyncio.run(main())

