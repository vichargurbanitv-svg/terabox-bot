import asyncio
import json
from telethon import TelegramClient, events
import aiohttp
from config import API_ID, API_HASH, BOT_TOKEN, RAPIDAPI_KEYS

bot = TelegramClient('bot', API_ID, API_HASH).start(bot_token=BOT_TOKEN)

async def get_direct_link(url):
    """Fetch direct video link from Terashare/Terabox via RapidAPI"""
    headers = {
        "x-rapidapi-host": "terabox-downloader-online-viewer-player-api.p.rapidapi.com",
        "x-rapidapi-key": RAPIDAPI_KEYS['online_player']
    }
    params = {"url": url}

    async with aiohttp.ClientSession() as session:
        async with session.get(
            "https://terabox-downloader-online-viewer-player-api.p.rapidapi.com/rapidapi",
            headers=headers,
            params=params
        ) as resp:
            if resp.status != 200:
                return None
            data = await resp.json()
            # Expected key containing video URL
            return data.get('direct_link') or data.get('url') or None

@bot.on(events.NewMessage(pattern=r"https?://.*"))
async def handler(event):
    link = event.raw_text.strip()
    await event.reply("⏳ Fetching direct video link...")
    try:
        direct_link = await get_direct_link(link)
        if not direct_link:
            await event.reply("❌ Failed to get direct video link. Unsupported link or API error.")
            return

        # Send video to Telegram
        await bot.send_message(event.chat_id, f"✅ Direct video link:\n{direct_link}")
        await bot.send_message(event.chat_id, "📤 Sending video...")
        await bot.send_file(event.chat_id, direct_link)
    except Exception as e:
        await event.reply(f"❌ Error: {str(e)}")

print("🤖 Terabox/Terashare Downloader Bot is running...")
bot.run_until_disconnected()
