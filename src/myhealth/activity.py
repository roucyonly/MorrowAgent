import csv
import io
import subprocess


WORK_NAMES = {
    "code.exe",
    "codex.exe",
    "cursor.exe",
    "devenv.exe",
    "idea64.exe",
    "pycharm64.exe",
    "word.exe",
    "excel.exe",
    "notion.exe",
    "obsidian.exe",
}

GAME_NAMES = {
    "steam.exe",
    "steamwebhelper.exe",
    "riotclientservices.exe",
    "leagueclient.exe",
    "valorant-win64-shipping.exe",
    "genshinimpact.exe",
    "starrail.exe",
    "dota2.exe",
    "cs2.exe",
    "minecraftlauncher.exe",
    "epicgameslauncher.exe",
}

IGNORE_NAMES = {
    "system",
    "system idle process",
    "registry",
    "smss.exe",
    "csrss.exe",
    "wininit.exe",
    "services.exe",
    "lsass.exe",
    "svchost.exe",
    "dwm.exe",
    "explorer.exe",
    "searchhost.exe",
    "startmenuexperiencehost.exe",
    "runtimebroker.exe",
}


def _normalise(name):
    return (name or "").strip().lower()


def _collect_with_psutil():
    import psutil

    names = []
    for process in psutil.process_iter(["name"]):
        try:
            name = _normalise(process.info.get("name"))
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
        if name and name not in IGNORE_NAMES:
            names.append(name)
    return sorted(set(names))


def _collect_with_tasklist():
    output = subprocess.check_output(
        ["tasklist", "/FO", "CSV", "/NH"],
        stderr=subprocess.DEVNULL,
        text=True,
        encoding="mbcs",
    )
    names = []
    for row in csv.reader(io.StringIO(output)):
        if row:
            name = _normalise(row[0])
            if name and name not in IGNORE_NAMES:
                names.append(name)
    return sorted(set(names))


def process_snapshot():
    try:
        names = _collect_with_psutil()
    except Exception:
        names = _collect_with_tasklist()

    work = sorted(name for name in names if name in WORK_NAMES)
    games = sorted(name for name in names if name in GAME_NAMES)
    if games:
        category = "game"
    elif work:
        category = "work"
    else:
        category = "other"

    return {
        "category": category,
        "work_processes": work,
        "game_processes": games,
        "visible_processes": names[:80],
    }
