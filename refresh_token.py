"""Extends the Instagram token (it lasts 60 days). Prints the new token to the file given as argv[1],
never to the log. The workflow then saves it back into the repo secret."""
import os, sys, json, urllib.request, urllib.parse
q = urllib.parse.urlencode({"grant_type": "ig_refresh_token", "access_token": os.environ["IG_TOKEN"]})
r = json.load(urllib.request.urlopen("https://graph.instagram.com/refresh_access_token?" + q, timeout=60))
open(sys.argv[1], "w").write(r["access_token"])
print("Token extended. Days left:", r["expires_in"] // 86400, "| changed:", r["access_token"] != os.environ["IG_TOKEN"])
