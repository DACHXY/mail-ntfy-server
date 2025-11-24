import asyncio
import base64
import os
import logging
from fastapi import FastAPI
import httpx
from model import MTARequest
from urllib.parse import quote

CA_BUNDLE_PATH = os.getenv("CA_BUNDLE_PATH", None)
NTFY_BASE_URL = os.getenv("NTFY_URL", "https://ntfy.sh")
NTFY_USER = os.getenv("NTFY_USER", "")
NTFY_TOPIC = os.getenv("NTFY_TOPIC", "mail")
NTFY_RCPTS = os.getenv("NTFY_RCPTS", "")  # test@example,test2@example
NTFY_FULL_URL = f"{NTFY_BASE_URL}/{NTFY_TOPIC}"

logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")

app = FastAPI()

logging.info(f"NTFY URL:   {NTFY_BASE_URL}")
logging.info(f"NTFY TOPIC: {NTFY_TOPIC}")
logging.info(f"NTFY USER:  {NTFY_USER.split(":", 1)[0]}")
logging.info(f"NTFY RCPTS: {NTFY_RCPTS}")


def get_message_id(payload: MTARequest) -> str | None:
    headers = payload.message.headers

    for h in headers:
        if h[0] == "Message-Id":
            return quote(h[1].strip())

    return None


def get_message_from(payload: MTARequest) -> str | None:
    headers = payload.message.headers
    for h in headers:
        if h[0] == "From":
            name = h[1].split("<", 1)[0].strip()

            if name != "":
                return name

            return h[1].split("<", 1)[1].strip().removesuffix(">")


async def send_notification(from_addr: str, contents: str, message_id: str):
    msg = f"{contents}"
    try:
        async with httpx.AsyncClient(
            timeout=5, verify=CA_BUNDLE_PATH or True
        ) as client:
            logging.info(f"Message-Id: {message_id}")
            headers = {
                "Title": f"{from_addr}",
                "Tags": "email",
                "Click": f"message://{message_id}",
            }

            # Add auth header
            if NTFY_USER != "":
                headers["Authorization"] = (
                    f"Basic {base64.b64encode(NTFY_USER.encode()).decode()}"
                )

            _ = await client.post(NTFY_FULL_URL, content=msg, headers=headers)
            logging.info(f"Sent ntfy notification: [{from_addr}] -> [{NTFY_FULL_URL}]")
    except Exception as e:
        logging.error(f"Failed to send ntfy: {e}")


@app.post("/")
async def handler(payload: MTARequest):
    envelope = payload.envelope or {}
    message = payload.message or {}

    mail_from = get_message_from(payload) or envelope.from_.address.lower()
    mail_rcpt_list = [x.address for x in envelope.to]

    matches = [rcpt for rcpt in mail_rcpt_list if rcpt in NTFY_RCPTS]

    message_id = get_message_id(payload)

    if matches:
        _ = asyncio.create_task(
            send_notification(mail_from, message.contents, message_id or "")
        )
    else:
        logging.info("No rcpt matched: skip")

    return {"action": "accept"}
