# video-dispatch

Sovereign YouTube mirror surface for [@DanyTheriault-j2k](https://www.youtube.com/@danytheriault-j2k).

**The doctrine**: YouTube is the storage and streaming layer. This repo is the canonical share URL. Every paste into X, WhatsApp, SMS, or email is `eveglyphdesign.github.io/video-dispatch/` — a URL under my name, on my infrastructure. If YouTube nukes a video, the metadata + SHA + a dated tombstone survives in git history.

## What runs here

- `.github/workflows/refresh.yml` — hourly cron. Calls the YouTube Data API, writes `videos.json`, regenerates `index.html`, commits, pushes. Zero manual step.
- `videos.json` — structured feed. All uploads, newest first.
- `index.html` — the public gallery at [eveglyphdesign.github.io/video-dispatch](https://eveglyphdesign.github.io/video-dispatch/).
- `friction-log.md` — dated, append-only. Any YouTube removal, API error, or policy violation gets logged here with the platform's own policy URL. Evidence, not inconvenience.
- `doctrine/no-psychology.md` — inherited from the EVE Glyph canon. No profiling, no "recommender," no behavioral nudges, no analytics, no cookies. Static HTML only.

## Share flow (30 seconds, any device)

1. Open YouTube app on iPhone / iPad → `+` → Upload → publish.
2. Within one hour, the video appears at `eveglyphdesign.github.io/video-dispatch/`.
3. Paste **that URL** into X. Not the YouTube URL.

That's it.

## Sovereignty guarantees

- Static HTML, no backend, no third-party JS (only YouTube's own embed player).
- `noindex, nofollow` on the gallery — this is a share surface, not a discovery surface.
- Founder credit: **Donat Omer Thériault**, per EVE Glyph doctrine.
- Channel: `UCiu98i_OgxYe1QYAYMq_ffg`.

© 2026 Dany Theriault. EVE “digital stem cell” glyph and glyph-based design principles — all rights reserved. Stewardship of rights of use and assignment for large public and institutional usage rests with the Pacific Utilities Design Council. Published as a time-stamped record of authorship and intent.

Pour le bien-être du peuple.
