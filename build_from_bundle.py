"""Run on the PC. Turns the phone bundle into media/ + schedule.json for the autoposter.
Usage: python build_from_bundle.py "D:/.../Hydra Intel Social/07 Phone bundle" [year]"""
import os, re, sys, json, shutil, datetime
from PIL import Image

SRC = sys.argv[1]
YEAR = int(sys.argv[2]) if len(sys.argv) > 2 else datetime.date.today().year
MON = {m: i for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}
PIN = "PINNED COMMENT (post after it goes live):"
shutil.rmtree("media", ignore_errors=True); os.makedirs("media")

def jpg(src, name):
    Image.open(src).convert("RGB").save(os.path.join("media", name), "JPEG", quality=92, subsampling=0)
    return name

items = []
for cap in sorted(f for f in os.listdir(SRC) if f.endswith("_caption.txt")):
    pre = cap[:-len("_caption.txt")]
    n, day, ist, typ = re.match(r"(\d+)_\w+-(\d+-\w+)_(\d{4})_(\w+)$", pre).groups()
    d, mon = day.split("-")
    # bundle times are India time (UTC+5:30); store as an exact moment
    when = datetime.datetime(YEAR, MON[mon], int(d), int(ist[:2]), int(ist[2:]),
                             tzinfo=datetime.timezone(datetime.timedelta(hours=5, minutes=30)))
    text = open(os.path.join(SRC, cap), encoding="utf-8").read().strip()
    caption, _, comment = text.partition(PIN)
    it = {"id": pre, "when": when.isoformat(), "type": typ, "ai_label": True,
          "caption": caption.strip(), "comment": comment.strip()}
    if typ == "reel":
        shutil.copy(os.path.join(SRC, pre + ".mp4"), os.path.join("media", n + "_reel.mp4"))
        it["files"] = [n + "_reel.mp4"]
        c = os.path.join(SRC, pre + "_cover.jpg")
        if os.path.exists(c): it["cover"] = jpg(c, n + "_cover.jpg")
    elif typ == "post":
        it["files"] = [jpg(os.path.join(SRC, pre + ".png"), n + "_post.jpg")]
    else:
        folder = os.path.join(SRC, pre)
        slides = sorted(os.listdir(folder), key=lambda s: int(re.search(r"(\d+)", s).group(1)))
        it["files"] = [jpg(os.path.join(folder, s), "%s_slide-%d.jpg" % (n, i)) for i, s in enumerate(slides, 1)]
    items.append(it)

json.dump(items, open("schedule.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
if not os.path.exists("posted.json"): open("posted.json", "w").write("{}\n")
print(len(items), "items;", len(os.listdir("media")), "media files")
