"""Read-only: how the page and its recent reels are doing (followers, views, reach, shares, saves, watch time).
Prints a table; posts and changes nothing. Run by .github/workflows/insights.yml (Actions -> page insights).

  IG_ACCESS_TOKEN=... IG_USER_ID=... python3 tools/insights.py [how-many-reels]
"""
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from post_instagram import GRAPH_FB, VERSION, call  # noqa: E402

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
MEDIA_METRICS = ["views", "reach", "likes", "comments", "shares", "saved", "total_interactions",
                 "ig_reels_avg_watch_time", "ig_reels_video_view_total_time"]


def get(path, token, **params):
    return call("GET", "%s/%s/%s" % (GRAPH_FB, VERSION, path), token, params=params, tries=2)


def media_insights(mid, token):
    out = {}
    try:
        r = get("%s/insights" % mid, token, metric=",".join(MEDIA_METRICS))
    except Exception as e:                                       # a metric the API refuses: ask one by one
        r = {"data": []}
        for m in MEDIA_METRICS:
            try:
                r["data"] += get("%s/insights" % mid, token, metric=m).get("data", [])
            except Exception as e2:
                out.setdefault("_err", str(e2)[:120])
    for d in r.get("data", []):
        v = d.get("values", [{}])[0].get("value") if d.get("values") else d.get("total_value", {}).get("value")
        out[d["name"]] = v
    return out


def main(argv):
    token, ig = os.environ["IG_ACCESS_TOKEN"], os.environ["IG_USER_ID"]
    n = int(argv[0]) if argv else 60
    acct = get(ig, token, fields="username,followers_count,follows_count,media_count")
    print("ACCOUNT @%s  followers %s  following %s  posts %s" % (acct.get("username"), acct.get("followers_count"),
                                                                acct.get("follows_count"), acct.get("media_count")))
    for metric, extra in (("follower_count", {"period": "day"}),
                          ("reach", {"period": "day", "metric_type": "total_value"}),
                          ("views", {"period": "day", "metric_type": "total_value"}),
                          ("follows_and_unfollows", {"period": "day", "metric_type": "total_value", "breakdown": "follow_type"}),
                          ("profile_links_taps", {"period": "day", "metric_type": "total_value"}),
                          ("accounts_engaged", {"period": "day", "metric_type": "total_value"})):
        try:
            since = int((dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=9)).timestamp())
            r = get("%s/insights" % ig, token, metric=metric, since=since, until=int(dt.datetime.now(dt.timezone.utc).timestamp()), **extra)
            for d in r.get("data", []):
                if d.get("values"):
                    print("  %-22s %s" % (d["name"], ", ".join("%s:%s" % (x["end_time"][5:10], x["value"]) for x in d["values"])))
                else:
                    tv = d.get("total_value", {})
                    print("  %-22s %s %s" % (d["name"], tv.get("value"), tv.get("breakdowns", "")))
        except Exception as e:
            print("  %-22s (not available: %s)" % (metric, str(e)[:140]))
    media, after = [], None
    while len(media) < n:
        p = {"fields": "id,caption,timestamp,media_product_type,like_count,comments_count", "limit": 50}
        if after:
            p["after"] = after
        r = get("%s/media" % ig, token, **p)
        media += r.get("data", [])
        after = r.get("paging", {}).get("cursors", {}).get("after")
        if not after or not r.get("data"):
            break
    print("\nREELS (newest first)   views  reach  likes  comm  share  saved  avg_watch_s  first caption line")
    tot = {}
    for m in media[:n]:
        ins = media_insights(m["id"], token)
        t = dt.datetime.strptime(m["timestamp"][:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc).astimezone(IST)
        cap = (m.get("caption") or "").split("\n")[0][:60]
        aw = ins.get("ig_reels_avg_watch_time")
        print("%s  %6s %6s %6s %5s %6s %6s %10s   %s%s" % (t.strftime("%m-%d %H:%M"), ins.get("views", "-"), ins.get("reach", "-"),
                                                   ins.get("likes", m.get("like_count", "-")), ins.get("comments", m.get("comments_count", "-")),
                                                   ins.get("shares", "-"), ins.get("saved", "-"),
                                                   "%.1f" % (aw / 1000.0) if isinstance(aw, (int, float)) else "-", cap,
                                                   ("  [%s]" % ins["_err"]) if "_err" in ins and not ins.get("views") else ""))
        for k in ("views", "reach", "likes", "comments", "shares", "saved"):
            if isinstance(ins.get(k), int):
                tot[k] = tot.get(k, 0) + ins[k]
    k = max(1, len(media[:n]))
    print("\nAVERAGE per reel over %d: %s" % (k, ", ".join("%s %.0f" % (a, b / k) for a, b in tot.items())))


if __name__ == "__main__":
    main(sys.argv[1:])
