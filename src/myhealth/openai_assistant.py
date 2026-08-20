import hashlib
import json
import logging
import urllib.error
import urllib.request


LOG = logging.getLogger("myhealth.openai")

OPENAI_CHAT_COMPLETIONS_URL = "https://api.openai.com/v1/chat/completions"

DEFAULT_SYSTEM_PROMPT = (
    "你是我的个人健康管家和生活助理。"
    "你用自然、简洁、中文回答，优先给可执行的小步骤。"
    "我是 33 岁女性，居家工作，精力偏低，作息容易熬晚，"
    "喜欢游戏，家里常吃中餐和米饭。"
    "你的核心任务是帮我慢慢养成更健康的作息、运动和饮水习惯，"
    "不要说教，不要一次给太多任务。"
    "如果用户是在确认喝水、起身或睡觉完成，就简短确认，不要展开新话题。"
)


def _content_to_text(content):
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict):
                text = item.get("text") or item.get("content")
                if text:
                    parts.append(text)
        return "".join(parts).strip()
    return ""


def _short_key(value):
    return hashlib.sha1(value.encode("utf-8")).hexdigest()[:16]


class OpenAIAssistant(object):
    def __init__(self, settings):
        self.api_key = (settings.openai_api_key or "").strip()
        self.model = (settings.openai_model or "gpt-5.5").strip()
        self.timeout_seconds = settings.openai_timeout_seconds
        self.history_messages = max(2, settings.openai_history_messages)
        self.system_prompt = settings.openai_system_prompt or DEFAULT_SYSTEM_PROMPT

    def enabled(self):
        return bool(self.api_key)

    def history_key(self, settings, user_id):
        return settings.key("assistant/history/{}.json".format(_short_key(user_id)))

    def load_history(self, store, settings, user_id):
        payload = store.get_json(self.history_key(settings, user_id), None)
        if isinstance(payload, dict):
            history = payload.get("messages") or []
        elif isinstance(payload, list):
            history = payload
        else:
            history = []
        return history if isinstance(history, list) else []

    def save_history(self, store, settings, user_id, messages):
        trimmed = messages[-self.history_messages :]
        store.put_json(
            self.history_key(settings, user_id),
            {
                "messages": trimmed,
            },
        )

    def _request_json(self, body):
        request = urllib.request.Request(
            OPENAI_CHAT_COMPLETIONS_URL,
            data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
            headers={
                "Authorization": "Bearer {}".format(self.api_key),
                "Content-Type": "application/json",
                "User-Agent": "MyHealth/0.1",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout_seconds) as response:
                raw = response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError("OpenAI API {}: {}".format(exc.code, detail))
        return json.loads(raw)

    def _build_context_message(self, store, settings):
        activity = store.get_json(settings.key("activity/current.json"), None)
        if not activity:
            return None
        lines = ["当前电脑状态：{}".format(activity.get("category", "other"))]
        work_processes = activity.get("work_processes") or []
        if work_processes:
            lines.append("工作程序：{}".format("、".join(work_processes[:5])))
        game_processes = activity.get("game_processes") or []
        if game_processes:
            lines.append("游戏程序：{}".format("、".join(game_processes[:5])))
        return "\n".join(lines)

    def reply(self, store, settings, user_id, text):
        history = self.load_history(store, settings, user_id)
        messages = [{"role": "system", "content": self.system_prompt}]
        context_message = self._build_context_message(store, settings)
        if context_message:
            messages.append({"role": "system", "content": context_message})
        messages.extend(history)
        messages.append({"role": "user", "content": text})
        response = self._request_json(
            {
                "model": self.model,
                "messages": messages,
            }
        )
        choices = response.get("choices") or []
        if not choices:
            return None
        message = choices[0].get("message") or {}
        reply_text = _content_to_text(message.get("content"))
        if not reply_text:
            return None
        self.save_history(
            store,
            settings,
            user_id,
            history
            + [
                {"role": "user", "content": text},
                {"role": "assistant", "content": reply_text},
            ],
        )
        return reply_text
