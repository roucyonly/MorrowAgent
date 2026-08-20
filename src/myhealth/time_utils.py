from datetime import datetime, timedelta, timezone

try:
    from zoneinfo import ZoneInfo
except ImportError:
    ZoneInfo = None


def timezone_for(name):
    if ZoneInfo:
        try:
            return ZoneInfo(name)
        except Exception:
            pass
    # The project defaults to Asia/Shanghai, which has no DST.
    return timezone(timedelta(hours=8))


def now(tz_name):
    return datetime.now(timezone_for(tz_name))


def parse_timestamp(value, tz_name):
    if not value:
        return None
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+0000"
    tail = text[-6:]
    if len(tail) == 6 and tail[0] in ("+", "-") and tail[3] == ":":
        text = text[:-3] + text[-2:]
    try:
        parsed = datetime.strptime(text, "%Y-%m-%dT%H:%M:%S%z")
    except ValueError:
        parsed = datetime.strptime(text, "%Y-%m-%dT%H:%M:%S")
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone_for(tz_name))
    return parsed.astimezone(timezone_for(tz_name))


def iso(value):
    return value.isoformat(timespec="seconds")


def minutes_since(value, current):
    if not value:
        return None
    return max(0, int((current - value).total_seconds() / 60))


def in_time_window(current_time, start, end):
    if start <= end:
        return start <= current_time < end
    return current_time >= start or current_time < end


def date_key(current):
    return current.strftime("%Y-%m-%d")


def recent_minutes(current, minutes):
    return current - timedelta(minutes=minutes)
