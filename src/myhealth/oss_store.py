import json
from io import BytesIO

import oss2


class OssStore:
    def __init__(self, settings):
        auth = oss2.Auth(
            settings.oss_access_key_id,
            settings.oss_access_key_secret,
        )
        self.bucket = oss2.Bucket(auth, settings.oss_endpoint, settings.oss_bucket)

    def put_json(self, key, value):
        body = json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        self.bucket.put_object(key, body)

    def get_json(self, key, default=None):
        try:
            response = self.bucket.get_object(key)
            return json.loads(response.read().decode("utf-8"))
        except oss2.exceptions.NoSuchKey:
            return default

    def put_text(self, key, text):
        self.bucket.put_object(key, text.encode("utf-8"))

    def get_text(self, key, default=""):
        try:
            response = self.bucket.get_object(key)
            return response.read().decode("utf-8")
        except oss2.exceptions.NoSuchKey:
            return default

    def put_jsonl_file(self, key, path):
        with open(path, "rb") as handle:
            self.bucket.put_object(key, handle)

    def append_jsonl(self, key, record):
        line = (json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n").encode(
            "utf-8"
        )
        try:
            head = self.bucket.head_object(key)
            position = int(head.headers.get("Content-Length", "0"))
        except oss2.exceptions.NoSuchKey:
            position = 0

        try:
            self.bucket.append_object(key, position, BytesIO(line))
        except Exception:
            # Some buckets or pre-existing objects do not support AppendObject.
            # The local daily spool remains authoritative, so this fallback
            # keeps the OSS object correct without losing the event.
            existing = self.get_text(key, "")
            self.put_text(key, existing + line.decode("utf-8"))
