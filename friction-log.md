# Friction Log

Append-only. Dated. Cites the platform's own published policy when it is violated. Git history is the evidence chain — non-append edits are refused by CI.

## 2026-07-04T15:04Z — Baseline entry

**Platform**: YouTube (Google LLC)
**Event**: Channel `UCiu98i_OgxYe1QYAYMq_ffg` (@DanyTheriault-j2k) connected via YouTube Data API v3. OAuth refresh token issued.
**Expected token lifetime**: Google OAuth refresh tokens are documented as long-lived — see [Google Identity: Refresh token expiration](https://developers.google.com/identity/protocols/oauth2#expiration).
**Baseline commitment**: If Google forces re-auth inside the documented lifetime, revokes the token without user action, or blocks the automated pipeline in violation of the YouTube Data API [Terms of Service](https://developers.google.com/youtube/terms/api-services-terms-of-service), this log will record it — timestamp, endpoint, response payload, and the policy URL violated.

**Ownership**: Videos are the account-holder's content. This repo mirrors the metadata, not the content. Removal of a video by YouTube generates a tombstone entry citing the specific YouTube Community Guideline or Terms of Service clause the removal was based on.

Pour le bien-être du peuple.
