"""Read-only: asks Meta which account IG_TOKEN belongs to. Posts nothing, never prints the token."""
import os, urllib.request, urllib.parse, urllib.error
t = os.environ["IG_TOKEN"].strip()
ID = "17841415841090807"
tests = [
    ("instagram /me",    "https://graph.instagram.com/v27.0/me", "user_id,username"),
    ("instagram /me/media", "https://graph.instagram.com/v27.0/me/media", "id"),
    ("facebook /id",     "https://graph.facebook.com/v27.0/" + ID, "id,username"),
    ("facebook /id/media", "https://graph.facebook.com/v27.0/" + ID + "/media", "id"),
    ("facebook /id/limit", "https://graph.facebook.com/v27.0/" + ID + "/content_publishing_limit", "quota_usage"),
]
for name, url, fields in tests:
    q = urllib.parse.urlencode({"fields": fields, "access_token": t})
    try:
        body = urllib.request.urlopen(url + "?" + q, timeout=60).read().decode()
        out = "OK  " + body
    except urllib.error.HTTPError as e:
        out = "NO  " + e.read().decode()
    print(name, "->", out.replace(t, "***")[:400])

# Can Meta fetch our files? Creates unpublished containers only (they expire by themselves). Never calls media_publish.
import json, time
B = "https://raw.githubusercontent.com/hydra-agents/hydra-intel-autopost/main/media/"
G = "https://graph.facebook.com/v27.0/"
for name, p in [("photo", {"image_url": B + "02_post.jpg", "is_ai_generated": "true"}),
                ("reel", {"media_type": "REELS", "video_url": B + "01_reel.mp4", "cover_url": B + "01_cover.jpg", "is_ai_generated": "true"})]:
    try:
        p["access_token"] = t
        cid = json.load(urllib.request.urlopen(G + ID + "/media", urllib.parse.urlencode(p).encode(), timeout=120))["id"]
        for _ in range(30):
            r = urllib.request.urlopen(G + cid + "?" + urllib.parse.urlencode({"fields": "status_code,status", "access_token": t})).read().decode()
            if "IN_PROGRESS" not in r: break
            time.sleep(10)
        print(name, "fetch ->", r.replace(t, "***"))
    except urllib.error.HTTPError as e:
        print(name, "fetch -> NO", e.read().decode().replace(t, "***")[:500])
