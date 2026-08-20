import argparse
import json

from .config import Settings
from .health_check import default_state, get_state, mark_confirmed, save_state
from .oss_store import OssStore
from .time_utils import iso, now


VALID_TASKS = {"water", "stand", "sleep"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", required=True, choices=sorted(VALID_TASKS))
    args = parser.parse_args()
    settings = Settings()
    store = OssStore(settings)
    current = now(settings.timezone)
    state = get_state(store, settings) or default_state()
    mark_confirmed(state, args.task, current)
    save_state(store, settings, state)
    store.append_jsonl(
        settings.key("health/confirmations.jsonl"),
        {"task": args.task, "timestamp": iso(current), "source": "clawbot"},
    )
    print(json.dumps({"ok": True, "task": args.task, "timestamp": iso(current)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
