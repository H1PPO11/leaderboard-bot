"""Screenshot playmon3y's BattleBlox leaderboard and post it to Discord.

Runs once and exits. GitHub Actions runs it every hour (see
.github/workflows/leaderboard.yml), so nothing has to stay running.

If the screenshot fails (page changed, slow, or a "verify you are human"
check shows up), it posts the same leaderboard as a text table instead,
using the page's public data feed.
"""

import datetime as dt
import json
import os
import sys

import requests

PAGE_URL = "https://playmon3y.battleblox.vip/"
API_URL = "https://playmon3y.battleblox.vip/api/lb/playmon3y"
WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL", "").strip()
IMAGE_PATH = "leaderboard.png"
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
)


def take_screenshot() -> str:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1100, "height": 900}, user_agent=UA)
        page.goto(PAGE_URL, wait_until="networkidle", timeout=60_000)
        # The table only appears once the real page has loaded.
        page.wait_for_selector("text=Weighted Wager", timeout=30_000)
        page.wait_for_timeout(1500)  # let images and the countdown settle
        page.locator("main").screenshot(path=IMAGE_PATH)
        browser.close()
    return IMAGE_PATH


def time_left(resets_at: str) -> str:
    end = dt.datetime.fromisoformat(resets_at.replace("Z", "+00:00"))
    secs = int((end - dt.datetime.now(dt.timezone.utc)).total_seconds())
    if secs <= 0:
        return "ended"
    d, rem = divmod(secs, 86400)
    h, rem = divmod(rem, 3600)
    return f"{d}d {h}h {rem // 60}m"


def post_screenshot(path: str) -> None:
    payload = {
        "content": f"**playmon3y Leaderboard** - <{PAGE_URL}>",
        "allowed_mentions": {"parse": []},
    }
    with open(path, "rb") as f:
        r = requests.post(
            WEBHOOK_URL,
            data={"payload_json": json.dumps(payload)},
            files={"file": ("leaderboard.png", f, "image/png")},
            timeout=30,
        )
    r.raise_for_status()


def post_table() -> None:
    r = requests.get(API_URL, headers={"User-Agent": UA}, timeout=30)
    r.raise_for_status()
    lb = r.json()["page"]["leaderboard"]

    lines = [f"{'#':<3}{'USER':<20}{'WEIGHTED':>11}{'PRIZE':>8}"]
    for e in lb["entries"]:
        lines.append(
            f"{e['rank']:<3}{e['username'][:19]:<20}"
            f"{e['wagered']:>11,.2f}{e['prize']:>8,.2f}"
        )

    embed = {
        "title": f"playmon3y Leaderboard - {lb['prizeTotal']} {lb['currencyLabel']}",
        "url": PAGE_URL,
        "description": "```\n" + "\n".join(lines) + "\n```",
        "footer": {"text": f"Time left: {time_left(lb['resetsAt'])}"},
        "color": 0xF5B400,
    }
    resp = requests.post(
        WEBHOOK_URL,
        json={"embeds": [embed], "allowed_mentions": {"parse": []}},
        timeout=30,
    )
    resp.raise_for_status()


def main() -> None:
    if not WEBHOOK_URL:
        sys.exit("DISCORD_WEBHOOK_URL is not set. Add it as a GitHub secret.")
    try:
        post_screenshot(take_screenshot())
        print("Posted screenshot.")
    except Exception as err:  # noqa: BLE001
        print(f"Screenshot failed ({err}); posting text table instead.")
        post_table()
        print("Posted text table.")


if __name__ == "__main__":
    main()
