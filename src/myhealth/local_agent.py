import argparse
import hashlib
import json
import os
import time
from datetime import datetime

from .activity import process_snapshot
from .config import Settings
from .oss_store import OssStore
from .time_utils import date_key, iso, now


def write_local_spool(path, event):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, ensure_ascii=False, separators=(",", ":")) + "\n")


def build_event(settings, current):
    return {
        "event_type": "desktop_activity",
        "device_id": settings.device_id,
        "timestamp": iso(current),
        "category": process_snapshot(),
    }


def run_once(settings, store=None, dry_run=False):
    current = now(settings.timezone)
    snapshot = process_snapshot()
    event = {
        "event_type": "desktop_activity",
        "device_id": settings.device_id,
        "timestamp": iso(current),
        "category": snapshot["category"],
        "work_processes": snapshot["work_processes"],
        "game_processes": snapshot["game_processes"],
        "visible_processes": snapshot["visible_processes"],
    }
    spool = os.path.join(
        settings.local_data_dir,
        "local_activity",
        "{}.jsonl".format(date_key(current)),
    )
    write_local_spool(spool, event)

    if not dry_run and store:
        key = settings.key("activity/{}.jsonl".format(date_key(current)))
        store.put_jsonl_file(key, spool)
        store.put_json(settings.key("activity/current.json"), event)
    return event


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    settings = Settings()
    store = None if args.dry_run else OssStore(settings)

    if args.once:
        print(json.dumps(run_once(settings, store, args.dry_run), ensure_ascii=False, indent=2))
        return

    while True:
        event = run_once(settings, store, False)
        print(
            "{} category={}".format(
                event["timestamp"],
                event["category"],
            ),
            flush=True,
        )
        time.sleep(max(15, settings.poll_seconds))


if __name__ == "__main__":
    main()
