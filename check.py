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
