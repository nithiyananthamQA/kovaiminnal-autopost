"""Storage of the power-cut pages (owner 30 Nov: "R2 ok, Cloudinary vendam"; the reference moved to R2 on 25 Nov, 5dfaba5a): pictures and reels
go to our own small Worker workers/media (R2 bucket powercut-media, public links, cleaned every day). Without the secrets MEDIA_URL + MEDIA_KEY
nothing changes (Kovai, Chennai: Cloudinary as before). Never prints the key."""
import hashlib
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

MAX_FILE = 95_000_000      # the Worker's limit


def _cfg():
    return (os.environ.get("MEDIA_URL") or "").strip().rstrip("/"), (os.environ.get("MEDIA_KEY") or "").strip()


def enabled():
    return all(_cfg())


def _page():
    return (os.environ.get("GITHUB_REPOSITORY", "").split("/")[-1].replace("-autopost", "") or "page").lower()


def put(data, name="img.jpg"):
    """bytes -> public https link. Raises on failure (the caller then uses Cloudinary)."""
    url, key = _cfg()
    if not url or not key:
        raise RuntimeError("media storage not set up (MEDIA_URL / MEDIA_KEY)")
    if not data or len(data) > MAX_FILE:
        raise RuntimeError(f"media storage: file of {len(data or b'')} bytes not accepted")
    ext = Path(name).suffix.lower() or ".jpg"
    link = f"{url}/{_page()}/{datetime.now(timezone.utc):%Y%m%d}/{hashlib.sha1(data).hexdigest()[:16]}{ext}"
    last = None
    for k in range(3):
        try:
            r = requests.put(link, data=data, headers={"Authorization": f"Bearer {key}"}, timeout=600)
            if r.status_code == 201:
                return link
            last = RuntimeError(f"media storage: HTTP {r.status_code}")
            if 400 <= r.status_code < 500 and r.status_code != 429:
                break      # a wrong key / name never gets better
        except requests.RequestException as e:
            last = RuntimeError(f"media storage: {type(e).__name__}")
        time.sleep(3 * (k + 1))
    raise last
