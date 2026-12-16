"""Publishes whatever is due in schedule.json to Instagram. Standard library only.
Env: IG_TOKEN (required unless DRY_RUN=1), MEDIA_BASE (public URL of the media folder, ends with /),
     DRY_RUN=1 to print what would happen, NOW=ISO time to pretend it is another moment (testing)."""
import os, sys, json, time, datetime, urllib.request, urllib.parse, urllib.error

API = "https://graph.facebook.com/v27.0"
ME = "/17841415841090807"   # @hydraintel. The Unified login token only works on graph.facebook.com
TOKEN = os.environ.get("IG_TOKEN", "").strip()
BASE = os.environ.get("MEDIA_BASE", "")
DRY = os.environ.get("DRY_RUN") == "1"
LATE_HOURS = 6          # an item more than this late is skipped, never posted late
UTC = datetime.timezone.utc

def call(method, path, **params):
    if DRY:
        print("   DRY", method, path, {k: (v if len(str(v)) < 90 else str(v)[:87] + "...") for k, v in params.items()})
        return {"id": "dry", "status_code": "FINISHED", "data": []}
    params["access_token"] = TOKEN
    data = urllib.parse.urlencode(params)
    url = API + path + ("?" + data if method == "GET" else "")
    req = urllib.request.Request(url, data=data.encode() if method == "POST" else None, method=method)
    try:
        return json.load(urllib.request.urlopen(req, timeout=120))
    except urllib.error.HTTPError as e:
        raise RuntimeError("Instagram said no (%s %s): %s" % (method, path, e.read().decode()[:600])) from None

def wait_ready(cid, minutes=10):
    for _ in range(minutes * 6):
        s = call("GET", "/" + cid, fields="status_code").get("status_code")
        if s == "FINISHED": return
        if s in ("ERROR", "EXPIRED"): raise RuntimeError("Instagram could not process the file (%s)" % s)
        time.sleep(10)
    raise RuntimeError("Instagram took too long to process the file")

def publish(it):
    ai = "true" if it.get("ai_label") else "false"
    url = lambda f: BASE + urllib.parse.quote(f)
    if it["type"] == "reel":
        p = dict(media_type="REELS", video_url=url(it["files"][0]), caption=it["caption"], share_to_feed="true", is_ai_generated=ai)
        if it.get("cover"): p["cover_url"] = url(it["cover"])
        cid = call("POST", ME + "/media", **p)["id"]
    elif it["type"] == "post":
        cid = call("POST", ME + "/media", image_url=url(it["files"][0]), caption=it["caption"], is_ai_generated=ai)["id"]
    else:
        kids = []
        for f in it["files"]:
            k = call("POST", ME + "/media", image_url=url(f), is_carousel_item="true")["id"]
            wait_ready(k); kids.append(k)
        cid = call("POST", ME + "/media", media_type="CAROUSEL", children=",".join(kids), caption=it["caption"], is_ai_generated=ai)["id"]
    wait_ready(cid)
    mid = call("POST", ME + "/media_publish", creation_id=cid)["id"]
    if it.get("comment"):
        try: call("POST", "/" + mid + "/comments", message=it["comment"])
        except Exception as e: print("   comment not added (add it by hand):", e)
    return mid

def already_live(it):
    """Second safety net against double posting: is the same caption already on the account?"""
    head = it["caption"][:80]
    recent = call("GET", ME + "/media", fields="caption", limit=15).get("data", [])
    return any((m.get("caption") or "").startswith(head) for m in recent)

def main():
    if not DRY and not TOKEN:
        print("IG_TOKEN is not set yet (SETUP.md step 4). Nothing posted."); return
    if not DRY and not BASE: sys.exit("MEDIA_BASE must be set")
    now = datetime.datetime.fromisoformat(os.environ["NOW"]) if os.environ.get("NOW") else datetime.datetime.now(UTC)
    items = json.load(open("schedule.json", encoding="utf-8"))
    posted = json.load(open("posted.json", encoding="utf-8"))
    failed = False
    for it in items:
        if it["id"] in posted: continue
        late = (now - datetime.datetime.fromisoformat(it["when"])).total_seconds() / 3600
        if late < 0: continue
        if late > LATE_HOURS:
            print("SKIPPED (more than %d hours late, post it by hand if wanted): %s" % (LATE_HOURS, it["id"]))
            posted[it["id"]] = {"status": "skipped-late", "at": now.isoformat()}
        else:
            print("PUBLISHING", it["id"])
            try:
                if already_live(it):
                    print("   already on the account, marking as done")
                    posted[it["id"]] = {"status": "found-on-account", "at": now.isoformat()}
                else:
                    posted[it["id"]] = {"status": "posted", "media_id": publish(it), "at": now.isoformat()}
                    print("   done")
            except Exception as e:
                print("   FAILED:", e); failed = True; continue    # stays unposted, retried on the next run
        if not DRY: json.dump(posted, open("posted.json", "w", encoding="utf-8"), indent=1)
    left = [i["id"] for i in items if i["id"] not in posted]
    print("Waiting:", len(left), "| next:", left[0] if left else "nothing left, add more to schedule.json")
    if failed: sys.exit(1)

if __name__ == "__main__": main()
