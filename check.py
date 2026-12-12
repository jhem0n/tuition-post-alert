import calendar
import hashlib
import html
import json
import os
import re
import sys
import time

import feedparser
import requests

TOKEN = os.environ.get("TG_TOKEN", "")
CHAT_ID = os.environ.get("TG_CHAT_ID", "")
FEEDS = [u.strip() for u in os.environ.get("FEEDS", "").splitlines() if u.strip()]

SEEN_FILE = "seen.json"
MAX_AGE_HOURS = 24   # er cheye purono post kokhono pathabe na
MAX_SEEN = 3000      # seen.json er size limit

# HSC r lokkhon: HSC, Class 11/12, XI/XII, Bangla
HSC = re.compile(r"hsc|class\W*(11|12)\b|\bxii?\b|এইচএসসি|একাদশ|দ্বাদশ", re.I)
# Physics ba Math er lokkhon (Higher Math o dhora porbe)
SUBJECT = re.compile(r"physics|\bphy\b|math|পদার্থ|গণিত|ম্যাথ|ফিজিক্স", re.I)


def wanted(text):
    return bool(HSC.search(text) and SUBJECT.search(text))


def clean(raw):
    text = re.sub(r"<br\s*/?>", "\n", raw)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text).replace("\u200e", "").replace("\u200f", "")
    return re.sub(r"\n\s*\n+", "\n", text).strip()


def send(text):
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{TOKEN}/sendMessage",
            data={
                "chat_id": CHAT_ID,
                "text": text[:4000],
                "disable_web_page_preview": "true",
            },
            timeout=20,
        )
        if not r.ok:
            print("Telegram error:", r.status_code, r.text)
        return r.ok
    except requests.RequestException as ex:
        print("Telegram request failed:", ex)
        return False


def main():
    if not TOKEN or not CHAT_ID:
        print("TG_TOKEN ba TG_CHAT_ID secret set kora nai")
        sys.exit(1)

    if os.environ.get("TEST") == "true":
        sys.exit(0 if send("✅ Bot kaj korche! Tuition alert ekhane ashbe.") else 1)

    if not FEEDS:
        print("FEEDS secret khali")
        sys.exit(1)

    first_run = not os.path.exists(SEEN_FILE)
    seen_list = [] if first_run else json.load(open(SEEN_FILE))
    seen = set(seen_list)

    def remember(keys):
        for k in keys:
            if k not in seen:
                seen.add(k)
                seen_list.append(k)

    now = time.time()

    for url in FEEDS:
        feed = feedparser.parse(url)
        if not feed.entries:
            print("Kono entry paoa jay nai:", url)
            continue
        name = feed.feed.get("title", "")

        for e in reversed(feed.entries):  # purono age, notun pore
            body = clean(e.get("summary") or e.get("title", ""))
            digest = hashlib.sha1(re.sub(r"\s+", " ", body).encode()).hexdigest()
            keys = {e.get("id") or e.get("link", digest), digest}

            if keys & seen:
                continue  # age dekhechi ba same content duplicate

            too_old = False
            if e.get("published_parsed"):
                age_h = (now - calendar.timegm(e.published_parsed)) / 3600
                too_old = age_h > MAX_AGE_HOURS

            if first_run or too_old or not wanted(body):
                remember(keys)
                continue

            msg = f"📚 {name}\n\n{body}\n\n🔗 {e.get('link', '')}"
            if send(msg):
                remember(keys)
            # send fail hole remember kora hobe na, porer run-e abar try korbe

    json.dump(seen_list[-MAX_SEEN:], open(SEEN_FILE, "w"), ensure_ascii=False)


if __name__ == "__main__":
    main()
