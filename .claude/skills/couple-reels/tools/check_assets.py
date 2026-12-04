"""What art is still missing? One report for the whole project (characters, casual looks, crowd, 3D sets, fonts, motions).

  python3 tools/check_assets.py          # exit 1 if anything required is missing; placeholders are listed as TODO
"""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prep_assets  # noqa: E402
from common import ASSETS, char_dir, load, outfit_dir, read_json  # noqa: E402

MARK = "PLACEHOLDER.txt"


def is_ph(folder):
    return os.path.exists(os.path.join(folder, MARK))


def main():
    events = load("looks")["looks"]
    chars = load("characters")
    missing, todo = [], []
    for who in chars["characters"]:
        jf = os.path.join(char_dir(who), "joints.json")
        if not os.path.exists(jf):
            missing.append("%s: joints.json" % who)
            continue
        if read_json(jf).get("placeholder"):
            todo.append("%s: joints.json + base/ are PLACEHOLDER (draw the real identity layers)" % who)
        for eid in events:
            od = outfit_dir(who, eid)
            try:
                prep_assets.prep(who, eid)
                if is_ph(od):
                    todo.append("%s %s outfit is PLACEHOLDER (%s)" % (who, eid, events[eid]["outfits"][who]["locked"]))
            except (prep_assets.AssetError, FileNotFoundError) as e:
                missing.append("%s %s: %s" % (who, eid, e))
    for eid, ev in events.items():
        cd = os.path.join(ASSETS, "crowd", eid)
        n = len(glob.glob(os.path.join(cd, "*.png")))
        if n < 8:
            missing.append("crowd %s: %d cards, need >= 8 (%s)" % (eid, n, ev["crowd_wardrobe"]))
        elif is_ph(cd):
            todo.append("crowd %s is PLACEHOLDER (%s)" % (eid, ev["crowd_wardrobe"]))
        elif not read_json(os.path.join(cd, "crowd.json")).get("no_animals_checked"):
            todo.append("crowd %s: look at every card, then set no_animals_checked: true in crowd.json" % eid)
    sets = load("sets")                                   # the 3D sets (art/sets/build_sets.py)
    for eid, names in sets["look_sets"].items():
        for n in names:
            f = os.path.join(ASSETS, "sets", n, sets["variants"][n][eid] + ".json")
            if not os.path.exists(f):
                missing.append("set %s for %s (python3 art/sets/build_sets.py)" % (os.path.relpath(f, ASSETS), eid))
    for n, v in sets["casual_sets"].items():
        f = os.path.join(ASSETS, "sets", n, v["variant"] + ".json")
        if not os.path.exists(f):
            missing.append("casual set %s (python3 art/sets/build_sets.py)" % os.path.relpath(f, ASSETS))
    for look in sets["looks"]:
        for who in ("vidhi", "abhishek"):
            if not os.path.isdir(outfit_dir(who, look)):
                missing.append("casual look %s for %s (python3 art/chibi/%s.py %s)" % (look, who, who, look))
    if len(glob.glob(os.path.join(ASSETS, "crowd", "C", "*.png"))) < 8:
        missing.append("casual crowd assets/crowd/C (python3 art/chibi/crowd.py C)")
    for f in ("Poppins-ExtraBold.ttf", "Poppins-Bold.ttf", "Hind-Bold.ttf", "Hind-SemiBold.ttf"):
        if not os.path.exists(os.path.join(ASSETS, "fonts", f)):
            missing.append("font assets/fonts/%s" % f)
    for f in glob.glob(os.path.join(ASSETS, "motions", "*.json")):
        try:
            assert json.load(open(f))["frames"]
        except Exception as e:                      # noqa: BLE001
            missing.append("motion %s unreadable: %s" % (os.path.basename(f), e))
    if not glob.glob(os.path.join(ASSETS, "music", "*.*")):
        todo.append("music: add original or licensed tracks to assets/music/ (none yet)")
    for m in missing:
        print("MISSING", m)
    for t in todo:
        print("TODO   ", t)
    print("assets: %d missing, %d todo" % (len(missing), len(todo)))
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
