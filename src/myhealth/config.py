import os
from datetime import time


def load_environment():
    # Keep the server compatible with the ECS image's Python 3.6.
    # A tiny .env loader is enough for this single-purpose service.
    path = os.getenv("MYHEALTH_ENV_FILE", ".env")
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as handle:
        for raw_line in handle:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            name, value = line.split("=", 1)
            name = name.strip()
            value = value.strip().strip('"').strip("'")
            os.environ.setdefault(name, value)


def env(name, default=None, required=False):
    value = os.getenv(name, default)
    if required and not value:
        raise RuntimeError("Missing required environment variable: {}".format(name))
    return value


def int_env(name, default):
    return int(env(name, str(default)))


def parse_hhmm(value):
    hour, minute = value.split(":", 1)
    return time(hour=int(hour), minute=int(minute))


class Settings:
    def __init__(self):
        load_environment()
        self.oss_endpoint = env("MYHEALTH_OSS_ENDPOINT", required=True)
        self.oss_bucket = env("MYHEALTH_OSS_BUCKET", required=True)
        self.oss_access_key_id = env("MYHEALTH_OSS_ACCESS_KEY_ID", required=True)
        self.oss_access_key_secret = env("MYHEALTH_OSS_ACCESS_KEY_SECRET", required=True)
        self.oss_prefix = env("MYHEALTH_OSS_PREFIX", "myhealth").strip("/")
        self.poll_seconds = int_env("MYHEALTH_POLL_SECONDS", 60)
        self.local_data_dir = env("MYHEALTH_LOCAL_DATA_DIR", "./data")
        self.device_id = env("MYHEALTH_DEVICE_ID", "windows-main")
        self.timezone = env("MYHEALTH_TIMEZONE", "Asia/Shanghai")
        self.quiet_start = parse_hhmm(env("MYHEALTH_QUIET_START", "01:30"))
        self.quiet_end = parse_hhmm(env("MYHEALTH_QUIET_END", "09:30"))
        self.stale_activity_minutes = int_env("MYHEALTH_STALE_ACTIVITY_MINUTES", 90)
        self.water_interval_minutes = int_env("MYHEALTH_WATER_INTERVAL_MINUTES", 60)
        self.stand_interval_minutes = int_env("MYHEALTH_STAND_INTERVAL_MINUTES", 50)
        self.sleep_reminder_interval_minutes = int_env(
            "MYHEALTH_SLEEP_REMINDER_INTERVAL_MINUTES",
            30,
        )
        self.sleep_start = parse_hhmm(env("MYHEALTH_SLEEP_START", "23:30"))
        self.clawbot_base_url = env(
            "MYHEALTH_CLAWBOT_BASE_URL",
            "https://ilinkai.weixin.qq.com",
        ).rstrip("/")
        self.clawbot_token = env("MYHEALTH_CLAWBOT_TOKEN", "")
        self.clawbot_target = env("MYHEALTH_CLAWBOT_TARGET", "")
        self.clawbot_context_token = env("MYHEALTH_CLAWBOT_CONTEXT_TOKEN", "")
        self.clawbot_app_id = env("MYHEALTH_CLAWBOT_APP_ID", "bot")
        self.clawbot_client_version = env("MYHEALTH_CLAWBOT_CLIENT_VERSION", "1")
        self.clawbot_agent = env("MYHEALTH_CLAWBOT_AGENT", "MyHealth/0.1")
        self.clawbot_poll_timeout_seconds = int_env(
            "MYHEALTH_CLAWBOT_POLL_TIMEOUT_SECONDS",
            35,
        )
        self.openai_api_key = env("OPENAI_API_KEY", "")
        self.openai_model = env("MYHEALTH_OPENAI_MODEL", env("OPENAI_MODEL", "gpt-5.5"))
        self.openai_timeout_seconds = int_env("MYHEALTH_OPENAI_TIMEOUT_SECONDS", 60)
        self.openai_history_messages = int_env("MYHEALTH_OPENAI_HISTORY_MESSAGES", 12)
        self.openai_system_prompt = env("MYHEALTH_OPENAI_SYSTEM_PROMPT", "").strip()

    def key(self, suffix):
        suffix = suffix.lstrip("/")
        return "{}/{}".format(self.oss_prefix, suffix)
