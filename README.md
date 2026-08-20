# MyHealth + Weixin ClawBot

This project connects a Windows local activity collector to an Alibaba Cloud ECS
health companion through Alibaba Cloud OSS and the direct Weixin ClawBot/iLink
HTTP API. It does not use OpenClaw.

The design is intentionally narrow:

- The local collector records process names and timestamps only.
- It does not capture screenshots, keystrokes, window titles, file contents, or
  browser contents.
- OSS is the shared state and event layer.
- A standalone ClawBot process on ECS owns inbound/outbound delivery.
- Its built-in loop asks the rule engine every 30 minutes whether a reminder is due.
- A reminder is suppressed during quiet hours or after an explicit confirmation.
- Silence is never treated as completion.
- If `OPENAI_API_KEY` is set, the same bot can also answer normal assistant chats
  with `gpt-5.5`.

## Repository layout

- `src/myhealth/local_agent.py`: Windows process/activity collector.
- `src/myhealth/health_check.py`: ECS-side reminder decision engine.
- `src/myhealth/health_confirm.py`: records an explicit completion.
- `src/myhealth/oss_store.py`: OSS JSON/JSONL storage adapter.
- `src/myhealth/clawbot_client.py`: direct Weixin ClawBot/iLink API client.
- `src/myhealth/clawbot_agent.py`: ECS long-poll and reminder process.
- `AGENTS.md`: repository-wide agent instructions.
- `devDoc/`: lifecycle docs, requirements anchors, and baselines.
- `agentSkills/myhealth-wiki/`: short routing wiki for the health bot area.
- `deploy/`: ECS systemd setup templates.
- `scripts/`: local Windows install/start helpers.

## Required secrets and identifiers

Create a private `.env` from `config.example.env`. At minimum:

- OSS endpoint, bucket, access key ID, and access key secret.
- A ClawBot/iLink token and, unless the first inbound message is used for pairing,
  a target Weixin user ID.
- Optional `OPENAI_API_KEY` and `MYHEALTH_OPENAI_MODEL=gpt-5.5` for the
  personal assistant reply path.

This repository does not include any credential.

## Local test

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item config.example.env .env
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m myhealth.local_agent --once --dry-run
```

For a real local collector:

```powershell
.\.venv\Scripts\python.exe -m myhealth.local_agent
```

To start the collector automatically when the current Windows user logs in:

```powershell
.\scripts\register_local_task.ps1
```

## ECS deployment

The ECS bootstrap script expects an Alibaba Cloud Linux 3 server and installs
the project under `/opt/myhealth`. It deliberately stops before enabling
outbound delivery until the ClawBot token and target have been filled in.

```bash
sudo bash deploy/bootstrap_ecs.sh
```

After setting the server environment file and copying the project:

```bash
sudo systemctl enable --now myhealth-clawbot.service
```

The first inbound message can populate `health/recipient.json` in OSS with the
sender ID and conversation context token. If you already know those values, put
them in `/etc/myhealth/myhealth.env`.
