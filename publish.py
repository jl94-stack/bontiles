#!/usr/bin/env python3
"""Around 14:00 and 18:00 Paris time, adds the next finished episode to feed.xml (once per slot). Zapier reads feed.xml and uploads the video to YouTube.
--now: publish immediately, whatever the time (used by the manual button)."""
import datetime as dt, json, os, sys
from email.utils import format_datetime
from xml.sax.saxutils import escape
from zoneinfo import ZoneInfo
def slot(n): m = n.hour * 60 + n.minute; return "14" if 13 * 60 + 30 <= m < 17 * 60 else "18" if 17 * 60 + 30 <= m < 21 * 60 else None
def pick(h, n, now=False):
    s = "test" if now else slot(n); day = n.date().isoformat()
    if not s or not now and any((x.get("posted") or {}).get("day") == day and x["posted"]["slot"] == s for x in h): return None
    W = [x for x in h if x.get("ready") and not x.get("posted")]; want = {"14": "classic", "18": "pop"}.get(s); e = next((x for x in W if x.get("style", "classic") == want), W[0] if W else None); return e and (e, dict(day=day, slot=s, at=n.isoformat()))
def feed(h, repo):
    it = []
    for e in sorted([x for x in h if x.get("posted") and x.get("ready")], key=lambda x: -x["n"])[:15]:
        u = f"https://github.com/{repo}/releases/download/ep{e['n']:03d}/video.mp4"
        it.append(f"<item><title>{escape(e['title'])}</title><description>{escape(e['description'])}</description><link>{u}</link><guid isPermaLink=\"false\">bonktiles-ep{e['n']:03d}</guid><pubDate>{format_datetime(dt.datetime.fromisoformat(e['posted']['at']))}</pubDate><enclosure url=\"{u}\" type=\"video/mp4\" length=\"{e.get('bytes', 0)}\"/></item>")
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>BonkTiles</title><link>https://github.com/{repo}</link><description>New episodes</description>\n' + "\n".join(it) + "\n</channel></rss>\n"
if __name__ == "__main__":
    h = json.load(open("history.json")); r = pick(h, dt.datetime.now(ZoneInfo("Europe/Paris")), "--now" in sys.argv)
    if not r: print("nothing to publish now"); sys.exit()
    r[0]["posted"] = r[1]; json.dump(h, open("history.json", "w"), indent=1, ensure_ascii=False); open("feed.xml", "w").write(feed(h, os.environ["GITHUB_REPOSITORY"])); print("published:", r[0]["title"], r[1])
