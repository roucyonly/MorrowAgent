import argparse
import json
import logging
import time

from .clawbot_client import ClawBotClient
from .config import Settings
from .health_check import choose_action, get_state, mark_confirmed, save_state
from .oss_store import OssStore
from .openai_assistant import OpenAIAssistant
from .time_utils import iso, now


LOG = logging.getLogger("myhealth.clawbot")


def text_from_message(message):
    parts = []
    for item in message.get("item_list") or []:
        text_item = item.get("text_item") or {}
        if text_item.get("text"):
            parts.append(text_item["text"])
    return "".join(parts).strip()


def task_from_confirmation(text):
    normalized = text.replace(" ", "").lower()
    if any(value in normalized for value in ("喝好了", "喝过水了", "喝水了", "已经喝水")):
        return "water"
    if any(
        value in normalized
        for value in (
            "起身了",
            "起身运动",
            "刚刚起身",
            "站起来了",
            "站过了",
            "活动了",
            "走动了",
        )
    ):
        return "stand"
    if any(value in normalized for value in ("准备睡了", "去睡了", "睡觉了", "已经睡了")):
        return "sleep"
    return None


def should_use_assistant(text):
    normalized = text.replace(" ", "").lower()
    if not normalized:
        return False
    if task_from_confirmation(normalized):
        return False
    if normalized in (
        "在",
        "嗯",
        "嗯嗯",
        "好",
        "好的",
        "收到",
        "ok",
        "okay",
        "知道了",
    ):
        return False
    if len(normalized) <= 2 and "?" not in normalized and "？" not in normalized:
        return False
    return True


def save_cursor(store, settings, cursor):
    store.put_text(settings.key("health/clawbot_updates_buf.txt"), cursor or "")


def load_cursor(store, settings):
    return store.get_text(settings.key("health/clawbot_updates_buf.txt"), "")


def save_recipient(store, settings, user_id, context_token):
    store.put_json(
        settings.key("health/recipient.json"),
        {
            "user_id": user_id,
            "context_token": context_token or "",
            "updated_at": iso(now(settings.timezone)),
        },
    )


def load_recipient(store, settings):
    recipient = store.get_json(settings.key("health/recipient.json"), None)
    if recipient:
        return recipient
    if settings.clawbot_target:
        return {
            "user_id": settings.clawbot_target,
            "context_token": settings.clawbot_context_token,
        }
    return None


def process_updates(store, settings, response, assistant=None, client=None):
    assistant_candidate = None
    for message in response.get("msgs") or []:
        if message.get("message_type") not in (None, 1):
            continue
        user_id = message.get("from_user_id") or message.get("to_user_id")
        if not user_id:
            continue
        context_token = message.get("context_token") or ""
        save_recipient(store, settings, user_id, context_token)
        text = text_from_message(message)
        task = task_from_confirmation(text)
        if task:
            state = get_state(store, settings)
            mark_confirmed(state, task, now(settings.timezone))
            save_state(store, settings, state)
            store.append_jsonl(
                settings.key("health/confirmations.jsonl"),
                {
                    "task": task,
                    "text": text,
                    "timestamp": iso(now(settings.timezone)),
                    "source": "clawbot",
                },
            )
            LOG.info("confirmed task=%s user=%s", task, user_id)
            continue

        if assistant and assistant.enabled() and should_use_assistant(text):
            assistant_candidate = {
                "user_id": user_id,
                "context_token": context_token,
                "text": text,
            }

    if assistant and client and assistant_candidate:
        try:
            reply = assistant.reply(
                store,
                settings,
                assistant_candidate["user_id"],
                assistant_candidate["text"],
            )
            if reply:
                client.send_text(
                    assistant_candidate["user_id"],
                    reply,
                    assistant_candidate.get("context_token", ""),
                )
                LOG.info("assistant reply sent user=%s", assistant_candidate["user_id"])
        except Exception:
            LOG.exception("assistant reply failed")


def send_due_reminder(store, settings, client):
    result = choose_action(settings, store)
    if result.get("action") != "REMIND":
        LOG.info("no reminder: %s", result.get("reason"))
        return
    recipient = load_recipient(store, settings)
    if not recipient or not recipient.get("user_id"):
        LOG.warning("reminder due but no recipient; wait for a ClawBot inbound message")
        return
    client.send_text(
        recipient["user_id"],
        result["message"],
        recipient.get("context_token", ""),
    )
    LOG.info("reminder sent task=%s user=%s", result["task"], recipient["user_id"])


def run(settings, once=False):
    store = OssStore(settings)
    client = ClawBotClient(settings)
    assistant = OpenAIAssistant(settings)
    cursor = load_cursor(store, settings)

    while True:
        try:
            response = client.get_updates(cursor)
            cursor = response.get("get_updates_buf") or cursor
            save_cursor(store, settings, cursor)
            process_updates(store, settings, response, assistant, client)
            send_due_reminder(store, settings, client)
        except Exception:
            LOG.exception("ClawBot polling failed")
            time.sleep(10)

        if once:
            return


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--log-level", default="INFO")
    args = parser.parse_args()
    logging.basicConfig(
        level=getattr(logging, args.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    run(Settings(), once=args.once)


if __name__ == "__main__":
    main()
