#!/usr/bin/env python3
"""
Fetch @DanyTheriault-j2k uploads from the YouTube Data API,
write videos.json, regenerate index.html.

Runs hourly under .github/workflows/refresh.yml.
Auth: YOUTUBE_API_KEY (public-data read; no OAuth needed for public uploads).
"""

import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

CHANNEL_ID = "UCiu98i_OgxYe1QYAYMq_ffg"
UPLOADS_PLAYLIST = "UUiu98i_OgxYe1QYAYMq_ffg"
API_KEY = os.environ.get("YOUTUBE_API_KEY", "").strip()
ROOT = Path(__file__).resolve().parent.parent


def fetch(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def list_uploads() -> list[dict]:
    """Page through the uploads playlist and return all items."""
    items: list[dict] = []
    page_token = ""
    while True:
        params = {
            "part": "snippet,contentDetails",
            "playlistId": UPLOADS_PLAYLIST,
            "maxResults": "50",
            "key": API_KEY,
        }
        if page_token:
            params["pageToken"] = page_token
        url = "https://www.googleapis.com/youtube/v3/playlistItems?" + urllib.parse.urlencode(params)
        data = fetch(url)
        items.extend(data.get("items", []))
        page_token = data.get("nextPageToken", "")
        if not page_token:
            break
    return items


def enrich(video_ids: list[str]) -> dict[str, dict]:
    """Batch fetch full video metadata (duration, stats, status)."""
    out: dict[str, dict] = {}
    for i in range(0, len(video_ids), 50):
        chunk = video_ids[i : i + 50]
        params = {
            "part": "snippet,contentDetails,status",
            "id": ",".join(chunk),
            "key": API_KEY,
        }
        url = "https://www.googleapis.com/youtube/v3/videos?" + urllib.parse.urlencode(params)
        data = fetch(url)
        for v in data.get("items", []):
            out[v["id"]] = v
    return out


def build_records(playlist_items: list[dict], enriched: dict[str, dict]) -> list[dict]:
    records: list[dict] = []
    for it in playlist_items:
        vid = it["contentDetails"]["videoId"]
        published = it["contentDetails"].get("videoPublishedAt") or it["snippet"].get("publishedAt")
        snip = it["snippet"]
        full = enriched.get(vid, {})
        full_snip = full.get("snippet", {})
        content = full.get("contentDetails", {})
        status = full.get("status", {})
        records.append({
            "video_id": vid,
            "title": full_snip.get("title") or snip.get("title", ""),
            "description": full_snip.get("description") or snip.get("description", ""),
            "published_at": published,
            "duration_iso": content.get("duration", ""),
            "privacy_status": status.get("privacyStatus", ""),
            "thumbnail": (full_snip.get("thumbnails", {}).get("high") or snip.get("thumbnails", {}).get("high", {})).get("url", ""),
            "youtube_url": f"https://www.youtube.com/watch?v={vid}",
            "embed_url": f"https://www.youtube.com/embed/{vid}",
            "share_url": f"https://eveglyphdesign.github.io/video-dispatch/#{vid}",
        })
    records.sort(key=lambda r: r["published_at"] or "", reverse=True)
    return records


def html_escape(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;").replace("'", "&#39;"))


def render_index(records: list[dict], stamp: str) -> str:
    if records:
        cards = "\n".join(
            f'''    <article class="card" id="{r["video_id"]}">
      <a href="{r["youtube_url"]}" target="_blank" rel="noopener">
        <img loading="lazy" src="{r["thumbnail"]}" alt="{html_escape(r["title"])}" width="480" height="360">
      </a>
      <h3><a href="{r["youtube_url"]}" target="_blank" rel="noopener">{html_escape(r["title"])}</a></h3>
      <p class="meta">{r["published_at"][:10] if r["published_at"] else ""} · <a href="#{r["video_id"]}">permalink</a></p>
    </article>'''
            for r in records
        )
        body = f'<main class="grid">\n{cards}\n  </main>'
    else:
        body = ('<main><p class="empty">No videos published yet. When you upload to '
                '<a href="https://www.youtube.com/@danytheriault-j2k" target="_blank" rel="noopener">@DanyTheriault-j2k</a>, '
                'they appear here within an hour.</p></main>')

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>Dany Theriault — Video Dispatch</title>
<style>
  :root {{ --fg:#111; --bg:#fff; --muted:#666; --line:#e5e5e5; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; color:var(--fg); background:var(--bg); }}
  header, footer {{ padding:1.5rem 2rem; border-bottom:1px solid var(--line); }}
  footer {{ border-top:1px solid var(--line); border-bottom:0; color:var(--muted); font-size:.85rem; }}
  .foot-canon {{ margin:.6rem 0 0; font-size:.72rem; line-height:1.5; color:var(--muted); }}
  header h1 {{ margin:0 0 .25rem; font-size:1.4rem; letter-spacing:-.01em; }}
  header p  {{ margin:0; color:var(--muted); font-size:.9rem; }}
  .grid {{ display:grid; gap:1.5rem; padding:2rem; grid-template-columns:repeat(auto-fill,minmax(320px,1fr)); }}
  .card {{ border:1px solid var(--line); padding:1rem; border-radius:6px; }}
  .card img {{ width:100%; height:auto; display:block; border-radius:3px; }}
  .card h3 {{ font-size:1rem; margin:.75rem 0 .25rem; }}
  .card a  {{ color:var(--fg); text-decoration:none; }}
  .card a:hover {{ text-decoration:underline; }}
  .meta {{ color:var(--muted); font-size:.8rem; margin:0; }}
  .empty {{ padding:3rem 2rem; color:var(--muted); }}
</style>
</head>
<body>
<header>
  <h1>Dany Theriault — Video Dispatch</h1>
  <p>Canonical share surface for <a href="https://www.youtube.com/@danytheriault-j2k" target="_blank" rel="noopener">@DanyTheriault-j2k</a>. Refreshed hourly.</p>
</header>
{body}
<footer>
  Site conçu sous la doctrine EVE Glyph Design. Fondateur du design&nbsp;: Donat Omer Thériault.
  Last refresh: {stamp}.
  <a href="friction-log.md">Friction log</a> · <a href="videos.json">JSON feed</a> · <a href="https://github.com/EVEglyphDesign/video-dispatch">Source</a>.
  <p class="foot-canon">© 2026 Dany Theriault. EVE “digital stem cell” glyph and glyph-based design principles — all rights reserved. Stewardship of rights of use and assignment for large public and institutional usage rests with the Pacific Utilities Design Council. Published as a time-stamped record of authorship and intent.</p>
</footer>
</body>
</html>
"""


def main() -> int:
    if not API_KEY:
        print("YOUTUBE_API_KEY missing — writing empty scaffold.", file=sys.stderr)
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        (ROOT / "videos.json").write_text(json.dumps({"generated_at": stamp, "channel_id": CHANNEL_ID, "count": 0, "videos": []}, indent=2))
        (ROOT / "index.html").write_text(render_index([], stamp))
        return 0

    playlist_items = list_uploads()
    video_ids = [it["contentDetails"]["videoId"] for it in playlist_items]
    enriched = enrich(video_ids) if video_ids else {}
    records = build_records(playlist_items, enriched)
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    (ROOT / "videos.json").write_text(json.dumps({
        "generated_at": stamp,
        "channel_id": CHANNEL_ID,
        "count": len(records),
        "videos": records,
    }, indent=2))
    (ROOT / "index.html").write_text(render_index(records, stamp))
    print(f"Wrote {len(records)} videos at {stamp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
