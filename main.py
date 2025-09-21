import asyncio
import logging
import time

import humanreadable as hr
from telethon.sync import TelegramClient, events
from telethon.tl.custom.message import Message

from config import ADMINS, API_HASH, API_ID, BOT_TOKEN, HOST, PASSWORD, PORT
from redis_db import db
from send_media import VideoSender
from terabox import get_data
from tools import extract_code_from_url, get_urls_from_string

# Initialize bot
bot = TelegramClient("main", API_ID, API_HASH)

log = logging.getLogger(__name__)


@bot.on(
    events.NewMessage(
        incoming=True,
        outgoing=False,
        func=lambda message: message.text
        and get_urls_from_string(message.text)
        and message.is_private,
    )
)
async def get_message(m: Message):
    asyncio.create_task(handle_message(m))


async def handle_message(m: Message):
    url = get_urls_from_string(m.text)
    if not url:
        return await m.reply("Please enter a valid URL.")

    hm = await m.reply("Sending you the media, please wait...")

    # Spam check
    is_spam = db.get(m.sender_id)
    if is_spam and m.sender_id not in ADMINS:
        ttl = db.ttl(m.sender_id)
        t = hr.Time(str(ttl), default_unit=hr.Time.Unit.SECOND)
        human_time = t.to_humanreadable()
        return await m.reply(
            f"You are spamming.\n**Please wait {human_time} and try again.**",
            parse_mode="markdown",
        )

    # Account activation check
    if_token_avl = db.get(f"active_{m.sender_id}")
    if not if_token_avl and m.sender_id not in ADMINS:
        return await hm.edit(
            "Your account is deactivated. Send /gen to activate it again."
        )

    # Extract short URL code
    shorturl = extract_code_from_url(url)
    if not shorturl:
        return await hm.edit("Seems like your link is invalid.")

    # Check if file is cached
    fileid = db.get_key(shorturl)
    if fileid:
        uid = db.get_key(f"mid_{fileid}")
        if uid:
            check = await VideoSender.forward_file(
                file_id=fileid, message=m, client=bot, edit_message=hm, uid=uid
            )
            if check:
                return

    # Fetch data from TeraBox API
    try:
        data = get_data(url)
    except Exception:
        return await hm.edit("Sorry! API is dead or maybe your link is broken.")

    if not data:
        return await hm.edit("Sorry! API is dead or maybe your link is broken.")

    # Set spam timer
    db.set(m.sender_id, time.monotonic(), ex=60)

    # File size check (limit 500MB)
    if int(data["sizebytes"]) > 524_288_000 and m.sender_id not in ADMINS:
        return await hm.edit(
            f"Sorry! File is too big.\n"
            f"**I can download only 500MB and this file is {data['size']}.**\n"
            f"Rather, you can download this file from the link below:\n{data['url']}",
            parse_mode="markdown",
        )

    # Send video
    sender = VideoSender(
        client=bot,
        data=data,
        message=m,
        edit_message=hm,
        url=url,
    )
    asyncio.create_task(sender.send_video())


# Start bot
bot.start(bot_token=BOT_TOKEN)
bot.run_until_disconnected()
