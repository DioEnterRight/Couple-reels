"""Publish one finished reel to Instagram (Meta Instagram Graph API, Content Publishing).

  IG_ACCESS_TOKEN=... IG_USER_ID=... python3 tools/post_instagram.py out/reels/2026-12-05/02_talk_pehla_message_E2.mp4 \
      --caption-file caption.txt [--video-url https://.../reel.mp4] [--dry-run]

Two kinds of token, picked from the token itself:
  * Facebook Login for Business (Page / user token, starts "EA"): graph.facebook.com. The MP4 is uploaded straight from
    this machine (resumable upload to rupload.facebook.com) - works with a PRIVATE GitHub repo.
  * Instagram Login (token starts "IG"): graph.instagram.com. Meta fetches the video from a PUBLIC URL (--video-url,
    e.g. the GitHub Release asset of a public repo).
Steps: create a REELS container (caption, share_to_feed, cover frame) -> upload -> wait until the container is FINISHED
-> media_publish -> print the permalink. Exit 0 = posted, 2 = failed (the message says why).
Setup: INSTAGRAM_SETUP.md (repo root).
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

VERSION = os.environ.get("IG_API_VERSION", "v25.0")
GRAPH_FB = os.environ.get("IG_GRAPH_BASE", "https://graph.facebook.com")
GRAPH_IG = os.environ.get("IG_GRAPH_BASE_IG", "https://graph.instagram.com")
RUPLOAD = os.environ.get("IG_RUPLOAD_BASE", "https://rupload.facebook.com")


class PostError(Exception):
    pass


class AuthError(PostError):
    """the token is expired / revoked: no reel is to blame (exit 3, the bot opens an issue for the owner)"""


def call(method, url, token, params=None, data=None, headers=None, auth="Bearer", tries=4):
    h = {"Authorization": "%s %s" % (auth, token)}
    h.update(headers or {})
    body = data
    if params is not None and method == "POST" and data is None:
        body = urllib.parse.urlencode(params).encode("utf-8")
        h["Content-Type"] = "application/x-www-form-urlencoded"
    elif params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    for n in range(tries):
        req = urllib.request.Request(url, data=body, method=method, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.loads(r.read().decode("utf-8") or "{}")
        except urllib.error.HTTPError as e:
            txt = e.read().decode("utf-8", "replace")
            try:
                err = json.loads(txt).get("error", {})
            except ValueError:
                err = {"message": txt[:300]}
            transient = e.code >= 500 or err.get("is_transient") or err.get("code") in (1, 2, 4, 17, 32, 613)
            if transient and n < tries - 1:
                wait = 15 * (n + 1)
                print("  meta %d (%s), retry in %d s" % (e.code, err.get("message", "")[:80], wait))
                time.sleep(wait)
                continue
            msg = "HTTP %d %s: %s" % (e.code, url.split("?")[0], err.get("error_user_msg") or err.get("message") or txt[:300])
            if err.get("code") in (190, 102) or (err.get("type") == "OAuthException" and e.code in (400, 401) and
                                                 "token" in str(err.get("message", "")).lower()):
                raise AuthError(msg)
            raise PostError(msg)
        except (urllib.error.URLError, TimeoutError) as e:
            if n < tries - 1:
                time.sleep(10 * (n + 1))
                continue
            raise PostError("network: %s" % e)
    raise PostError("no answer")


def wait_ready(base, cid, token, timeout=900):
    t0 = time.time()
    while time.time() - t0 < timeout:
        st = call("GET", "%s/%s/%s" % (base, VERSION, cid), token, params={"fields": "status_code,status"})
        code = st.get("status_code")
        print("  container %s: %s" % (cid, code))
        if code in ("FINISHED", "PUBLISHED"):
            return
        if code in ("ERROR", "EXPIRED"):
            raise PostError("Meta could not process the video: %s" % st.get("status"))
        time.sleep(10)
    raise PostError("the video was still processing after %d s" % timeout)


MAX_HASHTAGS = 5          # owner, 7 Dec 2026: five hashtags a post, never more (data/brand.json hashtag_max)


UPLOAD_PAUSES = [90, 240]           # waits before the 2nd and 3rd try of the upload (never of the publish)


def cap_hashtags(caption, n=MAX_HASHTAGS):
    """keep the first n hashtags of the caption's last line (a hand-edited caption can never carry a pile of tags)"""
    lines = caption.rstrip().split("\n")
    tags = lines[-1].split()
    if tags and all(t.startswith("#") for t in tags) and len(tags) > n:
        lines[-1] = " ".join(tags[:n])
    return "\n".join(lines)


def already_posted(caption, token, ig_user, hours=36):
    """the reel is on Instagram already (a publish whose answer got lost): never post it twice"""
    base = GRAPH_IG if token.startswith("IG") else GRAPH_FB
    key = " ".join(caption.split())[:90]
    try:
        media = call("GET", "%s/%s/%s/media" % (base, VERSION, ig_user), token,
                     params={"fields": "id,caption,timestamp,permalink", "limit": "12"}, tries=2).get("data", [])
    except AuthError:
        raise
    except PostError as e:
        print("  (could not read recent posts: %s)" % e)
        return None
    now = time.time()
    for m in media:
        cap = " ".join((m.get("caption") or "").split())[:90]
        try:
            ts = time.mktime(time.strptime(m.get("timestamp", "")[:19], "%Y-%m-%dT%H:%M:%S")) - time.timezone
        except ValueError:
            ts = now
        if cap and cap == key and now - ts < hours * 3600:
            return m
    return None


def check_token(token, ig_user):
    """-> (ok, days_left or None, text). Facebook-Login tokens report their expiry; Instagram-Login ones are refreshed
    (Meta keeps the same token alive for another 60 days when it is refreshed before it runs out)"""
    try:
        if token.startswith("IG"):
            call("GET", "%s/%s/me" % (GRAPH_IG, VERSION), token, params={"fields": "user_id,username"}, tries=2)
            try:
                r = call("GET", "%s/refresh_access_token" % GRAPH_IG, token, params={"grant_type": "ig_refresh_token"}, tries=2)
                days = int(r.get("expires_in", 0)) // 86400
                same = r.get("access_token") == token
                return True, days if same else None, ("refreshed, valid %d more days" % days if same else
                                                      "valid (refresh gave a new token - renew the secret within 60 days)")
            except PostError as e:
                return True, None, "valid (refresh refused: %s)" % e
        d = call("GET", "%s/%s/debug_token" % (GRAPH_FB, VERSION), token, params={"input_token": token}, tries=2).get("data", {})
        if not d.get("is_valid", True):
            return False, 0, "token invalid: %s" % d.get("error", {}).get("message", "")
        exp = int(d.get("expires_at") or 0)
        if exp == 0:
            return True, None, "valid, never expires"
        days = int((exp - time.time()) // 86400)
        return days > 0, days, "valid, expires in %d days" % days
    except AuthError as e:
        return False, 0, str(e)
    except PostError as e:
        try:
            call("GET", "%s/%s/%s" % (GRAPH_FB, VERSION, ig_user), token, params={"fields": "username"}, tries=2)
            return True, None, "valid (expiry unknown: %s)" % str(e)[:120]
        except AuthError as e2:
            return False, 0, str(e2)
        except PostError as e2:
            return True, None, "could not check (%s)" % str(e2)[:120]


def post(mp4, caption, token, ig_user, video_url=None, thumb_ms=1000, dry=False, cover_url=None):
    """cover_url = public JPEG (the designed cover card); if Meta cannot use it the reel goes out with the
    thumb_ms frame instead - a cover never blocks a post"""
    ig_login = token.startswith("IG")
    base = GRAPH_IG if ig_login else GRAPH_FB
    fields = {"media_type": "REELS", "caption": caption, "share_to_feed": "true", "thumb_offset": str(thumb_ms)}
    size = os.path.getsize(mp4)
    if ig_login and not video_url:
        raise PostError("an Instagram-Login token needs --video-url (a public link to the MP4, e.g. a public repo's release "
                        "asset). With a private repo use a Facebook-Login (Page) token instead - see INSTAGRAM_SETUP.md")
    if dry:
        print("dry run: would post %s (%.1f MB) via %s as %s%s" % (os.path.basename(mp4), size / 1e6, base, ig_user,
                                                               (" with cover " + cover_url) if cover_url else ""))
        print("caption:\n" + caption)
        return {"dry_run": True}

    def container(flds):
        if video_url:                                                  # Meta downloads it
            c = call("POST", "%s/%s/%s/media" % (base, VERSION, ig_user), token, params=dict(flds, video_url=video_url))
            cid = c["id"]
        else:                                                          # resumable upload of the local file
            c = call("POST", "%s/%s/%s/media" % (base, VERSION, ig_user), token, params=dict(flds, upload_type="resumable"))
            cid = c["id"]
            uri = c.get("uri") or "%s/ig-api-upload/%s/%s" % (RUPLOAD, VERSION, cid)
            if uri.startswith("/") or not uri.startswith("http"):
                uri = "%s/ig-api-upload/%s" % (RUPLOAD, uri.lstrip("/"))
            with open(mp4, "rb") as f:
                up = call("POST", uri, token, data=f.read(), auth="OAuth",
                          headers={"offset": "0", "file_size": str(size), "Content-Type": "application/octet-stream"})
            if up.get("success") is False:
                raise PostError("upload refused: %s" % up)
            print("  uploaded %.1f MB" % (size / 1e6))
        wait_ready(base, cid, token)
        return cid

    def ready_container():
        if cover_url:
            try:
                return container(dict(fields, cover_url=cover_url)), True
            except PostError as e:
                print("  cover not accepted (%s) - posting with the %d ms frame instead" % (e, thumb_ms))
        return container(fields), False

    # nothing is public before media_publish, so a failed upload / processing is simply tried again with a fresh
    # container (7 Dec 2026: Meta answered ProcessingFailedError for reel 2 once, and the reel missed its slot)
    for attempt, pause in enumerate(UPLOAD_PAUSES + [None]):
        try:
            cid, cover_used = ready_container()
            break
        except PostError as e:
            if pause is None or isinstance(e, AuthError):
                raise
            print("  attempt %d failed (%s) - trying again in %d s" % (attempt + 1, str(e)[:160], pause))
            time.sleep(pause)
    pub = call("POST", "%s/%s/%s/media_publish" % (base, VERSION, ig_user), token, params={"creation_id": cid})
    mid = pub["id"]
    link = ""
    try:
        link = call("GET", "%s/%s/%s" % (base, VERSION, mid), token, params={"fields": "permalink"}).get("permalink", "")
    except PostError:
        pass
    print("posted: %s %s" % (mid, link))
    return {"media_id": mid, "permalink": link, "file": os.path.basename(mp4), "time": int(time.time()), "cover": cover_used}


def main(argv):
    ap = argparse.ArgumentParser()
    if argv[:1] == ["--check-token"]:
        ok, days, text = check_token(os.environ.get("IG_ACCESS_TOKEN", ""), os.environ.get("IG_USER_ID", ""))
        print(json.dumps({"ok": ok, "days_left": days, "text": text}))
        return 0
    ap.add_argument("mp4")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--caption")
    g.add_argument("--caption-file")
    ap.add_argument("--video-url", help="public URL of the same MP4 (needed with an Instagram-Login token)")
    ap.add_argument("--thumb-ms", type=int, default=1000, help="cover frame, ms into the reel (the hook card)")
    ap.add_argument("--cover-url", help="public JPEG to use as the cover (the designed cover card); wins over --thumb-ms")
    ap.add_argument("--out", help="write the result JSON here")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--dedupe", action="store_true", help="first check Instagram: the same caption in the last 36 h = done")
    a = ap.parse_args(argv)
    caption = a.caption if a.caption is not None else open(a.caption_file, encoding="utf-8").read().strip()
    token, ig_user = os.environ.get("IG_ACCESS_TOKEN", ""), os.environ.get("IG_USER_ID", "")
    if not a.dry_run and not (token and ig_user):
        print("IG_ACCESS_TOKEN and IG_USER_ID are not set (GitHub: Settings -> Secrets and variables -> Actions)")
        return 2
    caption = cap_hashtags(caption)[:2200]
    try:
        old = already_posted(caption, token, ig_user) if a.dedupe and not a.dry_run else None
        if old:
            print("already on Instagram: %s %s - marked posted, not posted again" % (old.get("id"), old.get("permalink", "")))
            res = {"media_id": old.get("id"), "permalink": old.get("permalink", ""), "file": os.path.basename(a.mp4),
                   "time": int(time.time()), "dedupe": True}
        else:
            res = post(a.mp4, caption, token or "EA-dry", ig_user or "IG_USER_ID", a.video_url, a.thumb_ms, a.dry_run, a.cover_url)
    except AuthError as e:
        print("instagram token: %s" % e)
        return 3
    except PostError as e:
        print("instagram: %s" % e)
        return 2
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
