"""Paths and loaders shared by every tool. The skill lives in <repo>/.claude/skills/couple-reels/."""
import json
import os

TOOLS = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(TOOLS)
REPO = os.path.abspath(os.path.join(SKILL, "..", "..", ".."))
DATA = os.path.join(SKILL, "data")
ASSETS = os.path.join(REPO, "assets")


def load(name):
    """data/<name>.json"""
    with open(os.path.join(DATA, name + ".json"), encoding="utf-8") as f:
        return json.load(f)


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path, obj):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def char_dir(who):
    return os.path.join(ASSETS, "characters", who)


def outfit_dir(who, outfit):
    return os.path.join(char_dir(who), "outfits", outfit)


def build_dir(who, outfit):
    return os.path.join(char_dir(who), "build", outfit)
