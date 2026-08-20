import argparse
import json
import os
import sys
import time
import urllib.parse
import urllib.request


DEFAULT_BASE_URL = "https://ilinkai.weixin.qq.com"


def request_json(base_url, method, endpoint, body=None, timeout=30):
    url = "{}/{}".format(base_url.rstrip("/"), endpoint.lstrip("/"))
    data = None
    headers = {}
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def write_env(path, result, base_url):
    replacements = {
        "MYHEALTH_CLAWBOT_BASE_URL": result.get("baseurl") or base_url,
        "MYHEALTH_CLAWBOT_TOKEN": result["bot_token"],
        "MYHEALTH_CLAWBOT_TARGET": result.get("ilink_user_id") or "",
    }
    existing = []
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as handle:
            existing = handle.read().splitlines()
    lines = []
    seen = set()
    for line in existing:
        name = line.split("=", 1)[0].strip() if "=" in line else ""
        if name in replacements:
            if name not in seen:
                lines.append("{}={}".format(name, replacements[name]))
                seen.add(name)
        else:
            lines.append(line)
    for name, value in replacements.items():
        if name not in seen:
            lines.append("{}={}".format(name, value))
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines).rstrip() + "\n")


def main():
    parser = argparse.ArgumentParser(
        description="QR login for the Tencent Weixin ClawBot/iLink protocol"
    )
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--save-env")
    parser.add_argument("--bot-type", default="3")
    args = parser.parse_args()

    qr = request_json(
        args.base_url,
        "POST",
        "ilink/bot/get_bot_qrcode?bot_type={}".format(
            urllib.parse.quote(args.bot_type, safe="")
        ),
        {"local_token_list": []},
    )
    qrcode = qr.get("qrcode")
    qr_url = qr.get("qrcode_img_content")
    if not qrcode or not qr_url:
        raise RuntimeError("QR endpoint returned no qrcode: {}".format(qr))

    print("请用手机微信扫描下面的 ClawBot 二维码链接：")
    print(qr_url)
    print("正在等待确认，二维码有效期约 5 分钟...")

    deadline = time.time() + 300
    while time.time() < deadline:
        query = urllib.parse.urlencode({"qrcode": qrcode})
        result = request_json(
            args.base_url,
            "GET",
            "ilink/bot/get_qrcode_status?{}".format(query),
            timeout=40,
        )
        status = result.get("status")
        if status == "confirmed":
            if not result.get("bot_token"):
                raise RuntimeError("Confirmed but bot_token is missing: {}".format(result))
            print("登录成功，bot id: {}".format(result.get("ilink_bot_id", "")))
            if args.save_env:
                write_env(args.save_env, result, args.base_url)
                print("已写入 {}".format(args.save_env))
            else:
                print("请把以下值写入 /etc/myhealth/myhealth.env：")
                print("MYHEALTH_CLAWBOT_BASE_URL={}".format(result.get("baseurl") or args.base_url))
                print("MYHEALTH_CLAWBOT_TOKEN={}".format(result["bot_token"]))
                print("MYHEALTH_CLAWBOT_TARGET={}".format(result.get("ilink_user_id") or ""))
            return
        if status in ("expired", "verify_code_blocked"):
            raise RuntimeError("二维码状态：{}".format(status))
        time.sleep(2)

    raise RuntimeError("二维码登录超时，请重新运行。")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
