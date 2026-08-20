import base64
import json
import os
import random
import time
import urllib.error
import urllib.request
import uuid


class ClawBotClient:
    """Small direct client for the Weixin ClawBot/iLink JSON API."""

    def __init__(self, settings):
        if not settings.clawbot_token:
            raise RuntimeError("Missing MYHEALTH_CLAWBOT_TOKEN")
        self.base_url = settings.clawbot_base_url
        self.token = settings.clawbot_token
        self.app_id = settings.clawbot_app_id
        self.client_version = settings.clawbot_client_version
        self.agent = settings.clawbot_agent
        self.poll_timeout_seconds = settings.clawbot_poll_timeout_seconds

    def _headers(self):
        uin = str(random.randint(0, 2 ** 32 - 1)).encode("utf-8")
        return {
            "Content-Type": "application/json",
            "AuthorizationType": "ilink_bot_token",
            "Authorization": "Bearer {}".format(self.token),
            "X-WECHAT-UIN": base64.b64encode(uin).decode("ascii"),
            "iLink-App-Id": self.app_id,
            "iLink-App-ClientVersion": self.client_version,
        }

    def _post(self, endpoint, body, timeout):
        url = "{}/{}".format(self.base_url.rstrip("/"), endpoint.lstrip("/"))
        request = urllib.request.Request(
            url,
            data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
            headers=self._headers(),
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                raw = response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError("{} {}: {}".format(endpoint, exc.code, detail))
        return json.loads(raw)

    def get_updates(self, cursor):
        return self._post(
            "ilink/bot/getupdates",
            {
                "get_updates_buf": cursor or "",
                "base_info": {
                    "channel_version": "myhealth-clawbot/0.1",
                    "bot_agent": self.agent,
                },
            },
            max(45, self.poll_timeout_seconds + 10),
        )

    def send_text(self, to_user_id, text, context_token=""):
        client_id = "myhealth-{}".format(uuid.uuid4().hex)
        body = {
            "msg": {
                "from_user_id": "",
                "to_user_id": to_user_id,
                "client_id": client_id,
                "message_type": 2,
                "message_state": 2,
                "item_list": [
                    {
                        "type": 1,
                        "text_item": {"text": text},
                    }
                ],
            },
            "base_info": {
                "channel_version": "myhealth-clawbot/0.1",
                "bot_agent": self.agent,
            },
        }
        if context_token:
            body["msg"]["context_token"] = context_token
        response = self._post("ilink/bot/sendmessage", body, 20)
        if response.get("ret") not in (None, 0):
            raise RuntimeError(
                "sendmessage ret={} errmsg={}".format(
                    response.get("ret"),
                    response.get("errmsg", ""),
                )
            )
        return response
