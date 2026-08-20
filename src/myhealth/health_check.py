import argparse
import json
from datetime import datetime

from .config import Settings
from .oss_store import OssStore
from .time_utils import (
    date_key,
    in_time_window,
    iso,
    minutes_since,
    now,
    parse_timestamp,
    recent_minutes,
)


TASKS = {
    "water": {
        "interval_key": "water_interval_minutes",
        "message": "健康管家提醒：请现在喝一杯水。喝完回复“喝好了”，我才会把这次记为完成。",
    },
    "stand": {
        "interval_key": "stand_interval_minutes",
        "message": "健康管家提醒：请离开椅子站一会儿，走动或伸展 3-5 分钟。完成后回复“起身了”。",
    },
    "sleep": {
        "interval_key": "sleep_reminder_interval_minutes",
        "message": "已经接近休息时间了。请结束游戏/工作，洗漱并准备睡觉；完成后回复“准备睡了”。",
    },
}


def default_state():
    return {
        "last_reminded_at": {},
        "last_confirmed_at": {},
        "confirmed_day": {},
    }


def get_state(store, settings):
    return store.get_json(settings.key("health/state.json"), default_state()) or default_state()


def save_state(store, settings, state):
    store.put_json(settings.key("health/state.json"), state)


def current_activity(store, settings):
    return store.get_json(settings.key("activity/current.json"), None)


def due_since(state, task, current, settings):
    last = parse_timestamp(state.get("last_reminded_at", {}).get(task), settings.timezone)
    confirmed = parse_timestamp(state.get("last_confirmed_at", {}).get(task), settings.timezone)
    baseline = confirmed if confirmed and (not last or confirmed >= last) else last
    if not baseline:
        return True
    interval = getattr(settings, TASKS[task]["interval_key"]) if TASKS[task]["interval_key"] else None
    return interval is None or minutes_since(baseline, current) >= interval


def mark_reminded(state, task, current):
    state.setdefault("last_reminded_at", {})[task] = iso(current)


def mark_confirmed(state, task, current):
    state.setdefault("last_confirmed_at", {})[task] = iso(current)
    state.setdefault("confirmed_day", {})[task] = date_key(current)


def choose_action(settings, store):
    current = now(settings.timezone)
    state = get_state(store, settings)
    activity = current_activity(store, settings)

    if not activity:
        return {"action": "NOOP", "reason": "no_activity"}

    activity_time = parse_timestamp(activity.get("timestamp"), settings.timezone)
    if not activity_time or minutes_since(activity_time, current) > settings.stale_activity_minutes:
        return {"action": "NOOP", "reason": "stale_activity"}

    if in_time_window(current.time(), settings.quiet_start, settings.quiet_end):
        return {"action": "NOOP", "reason": "quiet_hours"}

    sleep_start = settings.sleep_start
    if current.time() >= sleep_start and state.get("confirmed_day", {}).get("sleep") != date_key(current):
        if due_since(state, "sleep", current, settings):
            mark_reminded(state, "sleep", current)
            save_state(store, settings, state)
            return {
                "action": "REMIND",
                "task": "sleep",
                "message": TASKS["sleep"]["message"],
                "category": activity.get("category", "other"),
                "timestamp": iso(current),
            }

    for task in ("water", "stand"):
        if due_since(state, task, current, settings):
            mark_reminded(state, task, current)
            save_state(store, settings, state)
            return {
                "action": "REMIND",
                "task": task,
                "message": TASKS[task]["message"],
                "category": activity.get("category", "other"),
                "timestamp": iso(current),
            }

    return {"action": "NOOP", "reason": "nothing_due", "timestamp": iso(current)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    settings = Settings()
    store = OssStore(settings)
    result = choose_action(settings, store)
    if args.json:
        print(json.dumps(result, ensure_ascii=False))
    else:
        print(result.get("message", result.get("reason", result["action"])))


if __name__ == "__main__":
    main()
